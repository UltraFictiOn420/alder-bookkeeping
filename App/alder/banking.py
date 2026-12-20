"""CSV review and one-to-one statement matching."""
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
    seen={}
    for x in c.events("Bank row"):
        d=x["data"]
        if d["bank"]==bank:
            key=d.get("reference",x["ref"]).casefold()
            seen.setdefault(key,{})[x["day"],d["amount"],d["memo"]]=x["id"]
    result = []
    try:
        for n,row in enumerate(reader,2):
            require(n<=501 and None not in row,"Check line length or split the file into groups of 500 rows.")
            ref = bank+"/"+field(row,"reference",90)
            group=seen.setdefault(ref.casefold(),{})
            when,amt,memo=day(row["date"]),money(row["amount"],signed=True),field(row,"description",160)
            signature=when,amt,memo
            duplicate=signature in group
            conflict=bool(group and not duplicate)
            item=dict(day=when,memo=memo,amount=amt,ref=ref,duplicate=duplicate,conflict=conflict)
            if conflict:
                # Bind approval to both the incoming row and the alternatives the reviewer saw.
                shown=list(group)[-4:]
                item.update(prior=[dict(day=a,amount=b,memo=d) for a,b,d in shown],priorCount=len(group),
                    review=digest(pack([ref,signature,shown,len(group)]).encode()))
            group.setdefault(signature,None)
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
                "Review all reused references. Go back and refresh the preview if your books changed.")
        added=skipped=0
        for row in records:
            if row["duplicate"]:
                continue
            ref=row["ref"]
            if row["conflict"]:
                if decisions[row["review"]]=="skip":
                    c.audit("Skipped bank conflict",ref+" "+row["review"][:12])
                    skipped+=1
                    continue
                ref="distinct-"+row["review"]
            c.event("Bank row",row["day"],dict(bank=bank,memo=row["memo"],amount=row["amount"],
                    reference=row["ref"],distinct=row["conflict"]),ref=ref)
            added+=1
        return {"added":added,"skipped":skipped}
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
    for pair in pairs:
        require(isinstance(pair,dict),"Select the matching journal lines.")
        row = c.get(pair.get("row"),"Bank row")
        line = find(c.db,"""SELECT l.*,j.day FROM lines l JOIN journals j ON j.id=l.journal
                     WHERE l.book=? AND l.id=? AND j.sealed=1""",c.id,number(pair.get("line")))
        require(row["id"] not in used and row["data"]["bank"]==line["code"]==bank and
                line["amount"]==row["data"]["amount"] and max(row["day"],line["day"])<=end,
                "Each statement row needs a unique line in the same account, with equal signed amount and eligible date.")
        used.add(row["id"])
        movement+=line["amount"]
        checked.append((row["id"],line["id"]))
    pending={x["id"] for x in state}
    require(len({x[1] for x in checked})==len(checked),"Use a ledger line only once per statement.")
    require(pending==used,"Match every unprocessed statement row through this date.")
    require(opening+movement==ending, "Statement difference is "+decimal_text(ending-opening-movement)+". Check the signed balances.")
    eid = c.event("Reconciliation",end,dict(bank=bank,opening=opening,movement=movement,ending=ending,count=len(used),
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

