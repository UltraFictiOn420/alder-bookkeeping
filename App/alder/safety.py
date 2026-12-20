"""Cutoff-specific approvals and append-only repairs for older books."""
from collections import defaultdict
from datetime import date,timedelta
from calendar import monthrange
from decimal import Decimal
from .core import require,day,decimal_text,field,digest,pack,rounded,number,rows
from .operations import month_index


def charges(c,events,cutoff):
    seen=defaultdict(list)
    for e in events:
        if e["kind"]=="Depreciation":
            seen[e["parent"]].append(e)
    for a in events:
        if a["kind"]!="Asset" or a["day"]>cutoff: continue
        d=a["data"]
        basis=d["cost"]-d["residual"]
        prior=seen[a["id"]]
        posted=sum(e["data"]["charge"] for e in prior)
        for i in range(len(prior)+1,d["months"]+1):
            yr,m=divmod(month_index(a["day"])+i-2,12)
            if yr>9998: break
            due=date(yr,m+1,monthrange(yr,m+1)[1]).isoformat()
            if due>cutoff: break
            target=rounded(Decimal(basis)*i/d["months"])
            yield dict(id=a["id"],ref=a["ref"],name=d["name"],due=due,index=i,amount=target-posted,locked=due<=c.info["locked"])
            posted=target


def catch_up(c,p):
    c.allow("Owner","Reviewer")
    a=c.get(p.get("id"),"Asset")
    when=day(p.get("day"))
    lock=c.info["locked"]
    require(when>lock and p.get("confirmed")=="yes","Confirm the schedule and choose an open posting date.")
    note=field(p,"reason",220)
    pending=[x for x in charges(c,c.events(),p.get("through") and day(p["through"]) or when) if x["id"]==a["id"]]
    require(pending and pending[-1]["due"]<=when and str(pending[0]["index"])==str(p.get("index")),
            "The schedule changed or the selected month has not ended. Review the schedule again.",409)
    if pending[0]["locked"]:
        limit=date.fromisoformat(lock)+timedelta(days=1)
        require(when[:7]==limit.isoformat()[:7],
                "Use the first open month after the lock so later charges stay in order.")
    for x in pending:
        effective=max(x["due"],when if x["locked"] else x["due"])
        require(effective>lock,"Choose an open posting date.")
        amount=x["amount"]
        if x["locked"]:
            require(not any(not r["locked"] and r["due"]<when for r in pending),
                    "Catch up the locked months in the first open month, then post the rest of the schedule.")
        memo="Depreciation "+a["ref"]+" / "+x["due"][:7]
        journal=c.post(effective,memo,"Depreciation",[("5600",amount),("1590",-amount)],a["data"].get("tag",""))
        c.event("Depreciation",effective,dict(charge=amount,month=x["index"],asset=a["ref"],due=x["due"],name=memo,
                tag=a["data"].get("tag",""),reason=note,catchUp=x["locked"],lock=lock),
                "schedule-"+str(a["id"])+"-"+str(x["index"]),journal,a["id"])
    return dict(journal=journal,posted=len(pending))


def years(c,cutoff):
    fiscal=int(c.info["config"]["fiscal"])
    data=defaultdict(lambda:defaultdict(int))
    for row in c.db.execute("""SELECT j.day,l.code,l.amount FROM journals j JOIN lines l ON l.journal=j.id
            JOIN accounts a ON a.book=j.book AND a.code=l.code WHERE j.book=? AND j.day>? AND j.day<=?
            AND j.sealed=1 AND a.kind IN ('Revenue','Expense')""",(c.id,c.info["locked"],cutoff)):
        dt=date.fromisoformat(row["day"])
        end=(date(dt.year+int(dt.month>=fiscal),fiscal,1)-timedelta(days=1)).isoformat()
        if end<=cutoff: data[end][row["code"]]-=row["amount"]
    return [dict(end=k,amount=sum(d.values())) for k,d in sorted(data.items()) if any(d.values())]


def conflicts(events):
    seen={}
    for e in events:
        if e["kind"]!="Bill": continue
        k=(e["data"]["contact"],e["ref"].strip().casefold())
        if k in seen:
            yield dict(ref=e["ref"],supplier=e["data"]["name"],first=seen[k],other=e["id"])
        else: seen[k]=e["id"]


def close_details(c,events,cutoff,access,mode):
    from . import staff,plans,unfinished
    people,hours,_=staff.state(events,cutoff)
    approved=[x for x in hours.values() if x["day"]<=cutoff and x["status"]=="Approved"]
    deficits=[]
    for i,p in people.items():
        for bank in ("vacation","sick"):
            shifts=[x for x in approved if x["staff"]==i and x[bank]]
            needed=sum(x[bank] for x in shifts)
            available=p[bank+"Balance"]
            if needed>available and shifts:
                deficits.append(dict(employee=p["code"],bank=bank,needed=needed,available=available,ids=[t["id"] for t in shifts]))
    due=[x for x in plans.state(events).values() if x["next"] and x["next"]<=cutoff and x["frequency"]!="Once"]
    missing=list(charges(c,events,cutoff))
    old=years(c,cutoff)
    outstanding=[x for x in old if x["end"]<cutoff or mode=="lock"]
    drafts=[dict(kind=x["kind"],day=x["fields"].get("day",""),rev=x["workRevision"],id=x["workId"])
            for x in unfinished.visible(c) if x["fields"].get("day","")<=cutoff]
    warnings=list(conflicts([e for e in events if e["day"]<=cutoff]))
    return dict(charges=missing,deficitCount=len(deficits),deficits=deficits if access else [],
         approved=[dict(id=t["id"],code=people[t["staff"]]["code"],day=t["day"],hours=sum(t[k] for k in staff.WORK)) for t in approved] if access else [],
         plans=due,years=old,priorYear=outstanding[0]["end"] if outstanding else "",drafts=drafts,duplicates=warnings)


def bind(c,summary,events,mode):
    end=summary["cutoff"]
    # Posted lines and events are immutable. Include later decisions referring to in-period records.
    js=rows(c.db,"""SELECT j.id,j.day,j.kind,sum(CASE WHEN l.amount>0 THEN l.amount ELSE 0 END) AS amount
        FROM journals j JOIN lines l ON l.journal=j.id WHERE j.book=? AND j.sealed=1 AND j.day<=?
        GROUP BY j.id ORDER BY j.id""",c.id,end)
    keys={r["id"] for r in js}
    ids={x["id"] for x in events if x["day"]<=end}
    for e in sorted(events,key=lambda e:e["id"]):
        if e["parent"] in ids or e["journal"] in keys:
            if e["kind"] not in ("Payment","Credit","Pay detail","Payroll","Depreciation","Repayment") or e["day"]<=end:
                ids.add(e["id"])
    included=[x for x in events if x["id"] in ids]
    if c.info["role"]=="Owner":
        summary["recent"]=[dict(x) for x in reversed(js[-5:])]
    summary.update(mode=mode,lastJournal=js[-1]["id"] if js else 0,journalCount=len(js))
    summary["reviewKey"]=digest(pack([c.id,c.user,summary,js,included]).encode())


def sign(c,check,p):
    token=p.get("reviewKey")
    require(token, "Review the cutoff before signing off.", 409)
    if token!=check["reviewKey"]:
        from .core import Problem
        last=int(p["lastJournal"]) if str(p.get("lastJournal","")).isdigit() and len(str(p["lastJournal"]))<=15 else 0
        new=rows(c.db,"""SELECT j.id,j.kind,j.day,sum(CASE WHEN l.amount>0 THEN l.amount ELSE 0 END) AS amount
            FROM journals j JOIN lines l ON j.id=l.journal WHERE j.book=? AND j.day<=? AND j.id>? AND j.sealed=1
            GROUP BY j.id ORDER BY j.id LIMIT 4""",c.id,check["cutoff"],last)
        msg=", ".join(f"J{r['id']} {r['kind']} {r['day']} {decimal_text(r['amount'])}" for r in new)
        raise Problem("This period changed since review. "+(msg or "A decision or record changed.")+" Review the cutoff again. The books remain open.",409)
    require(not check["charges"],"Review missing depreciation charges before closing.")
    require(not check["deficitCount"],"Approved leave exceeds available hours. Review the shift or an authorized advance first.")
    require(not check["plans"],"Review and post or explicitly skip due recurring plans first.")
    require(not check["duplicates"],"Duplicate supplier bills detected in this copy. Review the original backup before closing.")
    c.event("Closing review",check["cutoff"],dict(mode=check["mode"],revision=check["reviewKey"],
            journals=check["journalCount"],reviewer=c.user,lastJournal=check["lastJournal"],years=check["years"],
            budgets=[e["id"] for e in c.events("Budget") if e["day"]<=check["cutoff"]]))
