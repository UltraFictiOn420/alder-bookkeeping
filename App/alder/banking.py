"""CSV review and exact or grouped statement matching."""
import csv
import io
from .core import day, field, money, require, rows, number, find, decimal_text, digest, pack


def preview(c,p):
    bank = c.account(p.get("bank"),controls=["bank","card"])
    body = p.get("csv")
    require(isinstance(body,str) and 0<len(body)<500000,"Paste a statement of up to 500 KB.")
    reader = csv.DictReader(io.StringIO(body.lstrip("\ufeff")),strict=True)
    require(reader.fieldnames==["date","description","amount","reference"],
            "Expected the header date,description,amount,reference in that order.")
    fingerprint=digest(body.encode())
    replay=any(x["data"]["added"] and x["data"]["bank"]==bank and x["data"]["fingerprint"]==fingerprint for x in c.events("Statement import"))
    history=[]
    occurrences={}
    for x in c.events("Bank row"):
        d=x["data"]
        if d["bank"]==bank:
            history.append(dict(ref=d.get("reference",x["ref"]),day=x["day"],amount=d["amount"],memo=d["memo"],id=x["id"]))
    prior=len(history)
    result=[]
    try:
        for n,row in enumerate(reader,2):
            require(n<=501 and None not in row and None not in row.values(),"Check line length or split the file into groups of 500 rows.")
            ref=bank+"/"+field(row,"reference",90)
            when,amt,memo=day(row["date"]),money(row["amount"],signed=True),field(row,"description",160)
            ident=(ref.casefold(),when,amt,memo.casefold())
            occurrences[ident]=occurrences.get(ident,0)+1
            same=lambda x:(x["day"],x["amount"],x["memo"].casefold())==ident[1:]
            reused=lambda x:x["ref"].casefold()==ident[0]
            count=sum(same(x) and reused(x) for x in history[:prior])
            duplicate=replay or count>=occurrences[ident]
            candidates=[x for x in history if reused(x) or same(x)]
            conflict=bool(candidates and not duplicate)
            item=dict(day=when,memo=memo,amount=amt,ref=ref,duplicate=duplicate,conflict=conflict,occurrence=occurrences[ident],sourceLine=n)
            if conflict:
                item.update(prior=candidates[-4:],priorCount=len(candidates),possible=len(candidates),
                    review=digest(pack([fingerprint,n,candidates]).encode()))
                if not reused(candidates[-1]):item["similar"]=candidates[-1]["ref"]
            history.append(dict(ref=ref,day=when,amount=amt,memo=memo,sourceLine=n))
            result.append(item)
    except (KeyError,csv.Error,ValueError,TypeError) as exc:
        raise ValueError(f"Invalid CSV near line {reader.line_num}.") from exc
    require(result,"The file has no data rows.")
    return result


def banking(c,p):
    bank = c.account(p.get("bank"),controls=["bank","card"])
    if p["action"]=="import":
        records = preview(c,p)
        decisions=p.get("decisions",{})
        needed={r["review"] for r in records if r["conflict"]}
        require(type(decisions) is dict and set(decisions)==needed and all(v in ("keep","skip") for v in decisions.values()),
                "Review reused references and similar amounts in Banking. For a transfer, omit this statement and import it separately for review.")
        reasons=p.get("reasons",{})
        require(isinstance(reasons,dict) and set(reasons)<=needed,"Check bank review notes.")
        reasons={k:field(reasons,k,180,True) or ("Confirmed separate occurrence" if v=="keep" else "Confirmed duplicate") for k,v in decisions.items()}
        added=skipped=duplicates=0
        for row in records:
            if row["duplicate"]:
                duplicates+=1
                continue
            ref=row["ref"]
            if row["conflict"]:
                if decisions[row["review"]]=="skip":
                    c.audit("Skipped bank conflict",ref+" "+row["review"][:12])
                    skipped+=1
                    continue
                ref="distinct-"+row["review"]
            c.event("Bank row",row["day"],dict(bank=bank,memo=row["memo"],amount=row["amount"],
                    reference=row["ref"],distinct=row["conflict"],source=digest(p["csv"].encode()),
                    sourceLine=row["sourceLine"],occurrence=row["occurrence"],reason=reasons.get(row.get("review"),"")),ref=ref)
            added+=1
        receipt=dict(added=added,skipped=skipped+duplicates,duplicates=duplicates,excluded=skipped,sourceRows=len(records))
        if added or skipped:
            c.event("Statement import",max(x["day"] for x in records),dict(receipt,bank=bank,fingerprint=digest(p["csv"].encode()),decisions=decisions,reasons=reasons))
        return receipt
    end = day(p.get("day"))
    recovery=p["action"]=="recoverBank"
    reason=""
    if recovery:
        c.allow("Owner","Reviewer")
        require(end<=c.info["locked"] and p.get("confirmed")=="yes",
                "Confirm a recovery statement inside the permanent lock.")
        reason=field(p,"reason",240)
    else:
        require(end>c.info["locked"],"The statement ends in a locked period. Use the reviewed recovery option in Banking.")
    past = [x for x in c.events("Reconciliation") if x["data"]["bank"]==bank]
    require(not past or past[-1]["day"]<end,"Select a date after the last statement.")
    opening = past[-1]["data"]["ending"] if past else 0
    ending = money(p.get("ending"),signed=True,zero=True)
    pairs = p.get("pairs")
    require(isinstance(pairs,list),"Select the statement matches.")
    state=[x for x in open_rows(c) if x["bank"]==bank and x["day"]<=end and not x["excluded"]]
    if recovery:
        require(state and all(x["locked"] and not x["late"] and not x["carried"] for x in state),
                "Recover only locked rows after the last statement. Review earlier rows in Banking.")
    else:
        require(not any(x["held"] for x in state),
                "Review the late or locked statement rows before bringing them into a later statement.")
    used = set()
    movement = 0
    checked = []
    byrow={}
    approved=[]
    from .cheques import instruments,statement_numbers
    labels=instruments(c)
    references={x["serial"] for x in labels if x["bank"]==bank}
    active={x["line"]:x["serial"] for x in labels if x["bank"]==bank and x["active"]}
    for pair in pairs:
        require(isinstance(pair,dict),"Select the matching journal lines.")
        row = c.get(pair.get("row"),"Bank row")
        line = find(c.db,"""SELECT l.*,j.day FROM lines l JOIN journals j ON j.id=l.journal
                     WHERE l.book=? AND l.id=? AND j.sealed=1""",c.id,number(pair.get("line")))
        require(row["data"]["bank"]==line["code"]==bank and max(row["day"],line["day"])<=end,
                "Match a line in this account dated through the statement end.")
        require((line["amount"]>0)==(row["data"]["amount"]>0),"Group movements of the same sign only.")
        numbers=statement_numbers(row,references)
        named=next((n for n in numbers if n!=active.get(line["id"])),None)
        if named:
            require(c.info["role"] in ("Owner","Reviewer"),
                    f"Cheque {named} conflicts with the register. Refer this row to the owner or reviewer.",403)
            require(pair.get("verified")=="yes" and str(pair.get("serial",""))==str(active.get(line["id"],"")),
                    f"Statement names cheque {named}. Verify the conflicting number and record evidence before matching.",409)
            approved.append(dict(row=row["id"],line=line["id"],named=named,statementNumbers=numbers,selected=active.get(line["id"]),reason=field(pair,"reason",220)))
        item=byrow.setdefault(row["id"],dict(total=0,amount=row["data"]["amount"],fee=0,day=row["day"],parts=0))
        item["total"]+=line["amount"]
        item["parts"]+=1
        if pair.get("fee"):
            require(not recovery and item["fee"]==0 and item["amount"]>0 and bank!="2150","Use one fee per open deposit.")
            item["fee"]=money(pair["fee"],zero=True)
        used.add(row["id"])
        checked.append((row["id"],line["id"]))
    for rid,item in byrow.items():
        fee=item["fee"]
        require(item["amount"]==item["total"]-fee,"Statement amount must equal selected lines less any processing fee.")
        if item["amount"]<0:
            require(item["parts"]==1,"Match each payment to its own statement row.")
        if fee:
            j=c.post(item["day"],"Deposit processing fee / bank row "+str(rid),"Deposit fee",[("5800",fee),(bank,-fee)])
            fee_line=find(c.db,"SELECT id FROM lines WHERE book=? AND journal=? AND code=?",c.id,j,bank)
            checked.append((rid,fee_line["id"]))
        movement+=item["amount"]
    pending={x["id"] for x in state}
    require(len({x[1] for x in checked})==len(checked),"Use a ledger line only once per statement.")
    require(pending==used,"Match every unprocessed statement row through this date.")
    require(opening+movement==ending, "Statement difference is "+decimal_text(ending-opening-movement)+". Check the signed balances.")
    at_sign=c.db.execute("SELECT coalesce(max(id),0) FROM journals WHERE book=?",(c.id,)).fetchone()[0]
    eid = c.event("Reconciliation",end,dict(lastJournal=at_sign,bank=bank,opening=opening,movement=movement,ending=ending,count=len(used),decisions=approved,groups=[dict(row=k,**x) for k,x in byrow.items() if x["parts"]>1 or x["fee"]],
                  **(dict(recovered=True,reason=reason,lock=c.info["locked"]) if recovery else {})),
                  ref=bank+"/"+end)
    if recovery:
        c.audit("Statement recovery",f"{bank} through {end} / {reason}")
    if checked:
        from .cheques import record_clearances
        record_clearances(c,checked,eid,end)
    c.db.executemany("INSERT INTO matches VALUES(?,?,?,?)",[(c.id,x,y,eid) for x,y in checked])
    return {"event":eid}



def open_rows(c,events=None):
    """Derive holds for new imports and for older books without mutating source rows."""
    events=events if events is not None else c.events()
    used={x["bankrow"] for x in rows(c.db,"SELECT bankrow FROM matches WHERE book=?",c.id)}
    last={}
    choices={}
    for e in events:
        if e["kind"]=="Reconciliation":
            key=e["data"]["bank"]
            last[key]=max(last.get(key,""),e["day"])
        elif e["kind"]=="Bank review":
            prev=choices.get(e["parent"])
            if not prev or e["id"]>prev["id"]:
                choices[e["parent"]]=e
    result=[]
    for e in events:
        if e["kind"]!="Bank row" or e["id"] in used:
            continue
        d=e["data"]
        statement=last.get(d["bank"],"")
        locked=e["day"]<=c.info["locked"]
        late=e["day"]<=statement
        choice=choices.get(e["id"],{})
        decision=choice.get("data",{})
        excluded=decision.get("decision")=="exclude"
        carried=decision.get("decision")=="carry" and decision.get("statement")==statement
        result.append(dict(id=e["id"],bank=d["bank"],day=e["day"],memo=d["memo"],amount=d["amount"],
                    ref=d.get("reference",e["ref"]),locked=locked,late=late,statement=statement,
                    held=(late or locked) and not (carried or excluded),excluded=excluded,carried=carried,
                    version=choice.get("id",0),reason=decision.get("reason","")))
    return result


def review(c,p):
    from .core import choice
    from datetime import date
    c.allow("Owner","Reviewer")
    ident=number(p.get("id"))
    item=next((x for x in open_rows(c) if x["id"]==ident),None)
    require(item and str(p.get("version","0"))==str(item["version"]),
            "Statement row changed. Refresh Banking before deciding.",409)
    action=choice(p.get("decision"),("exclude","carry","restore"),"statement decision")
    require((action=="restore")==bool(item["excluded"] or item["carried"]),"Reopen the earlier decision first.")
    require(action!="carry" or item["held"],"This row is already eligible for matching.")
    reason=field(p,"reason",240)
    require(p.get("confirmed")=="yes","Confirm the source statement and your reason.")
    event=c.event("Bank review",date.today().isoformat(),dict(decision=action,reason=reason,bank=item["bank"],
                  reference=item["ref"],rowDay=item["day"],statement=item["statement"],locked=c.info["locked"],
                  previous=item["version"]),parent=ident)
    return {"event":event}
