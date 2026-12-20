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
    require(end>c.info["locked"],"The statement ends in a locked period.")
    past = [x for x in c.events("Reconciliation") if x["data"]["bank"]==bank]
    require(not past or past[-1]["day"]<end,"Select a date after the last statement.")
    opening = past[-1]["data"]["ending"] if past else 0
    ending = money(p.get("ending"),signed=True,zero=True)
    pairs = p.get("pairs")
    require(isinstance(pairs,list),"Select the statement matches.")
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
    pending = {x["id"] for x in c.events("Bank row") if x["data"]["bank"]==bank and x["day"]<=end}
    pending -= {m["bankrow"] for m in rows(c.db,"SELECT bankrow FROM matches WHERE book=?",c.id)}
    require(pending==used,"Match every unprocessed statement row through this date.")
    require(opening+movement==ending, "Statement difference is "+decimal_text(ending-opening-movement)+". Check the signed balances.")
    eid = c.event("Reconciliation",end,dict(bank=bank,opening=opening,movement=movement,ending=ending,count=len(used)),
                  ref=bank+"/"+end)
    c.db.executemany("INSERT INTO matches VALUES(?,?,?,?)",[(c.id,x,y,eid) for x,y in checked])
    return {"event":eid}

