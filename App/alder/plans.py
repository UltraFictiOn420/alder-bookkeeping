"""Non-posting journal and trade templates with manually reviewed occurrences."""
from calendar import monthrange
from datetime import date,timedelta
from .core import require,day,choice,field,number,Problem
from .trade import issue

FREQUENCIES=("Once","Weekly","Biweekly","Monthly","Quarterly","Yearly")
ACTIONS=("savePlan","postPlan","skipPlan","stopPlan")


def due_date(start,frequency,count):
    if frequency=="Once":
        return start if count==0 else ""
    initial=date.fromisoformat(start)
    if frequency in ("Weekly","Biweekly"):
        dt=initial+timedelta(days=count*(7 if frequency=="Weekly" else 14))
    else:
        number=initial.month-1+count*{"Monthly":1,"Quarterly":3,"Yearly":12}[frequency]
        year,month=initial.year+number//12,number%12+1
        if year>9998:
            return ""
        dt=initial.replace(year=year,month=month,day=min(initial.day,monthrange(year,month)[1]))
    return dt.isoformat() if dt.year<9999 else ""


def state(events):
    plans={}
    for e in sorted(events,key=lambda e:e["id"]):
        if e["kind"]=="Template":
            d=e["data"]
            plans[e["id"]]=dict(id=e["id"],name=e["ref"],kind=d["payload"]["kind"],frequency=d["frequency"],start=e["day"],
                                end=d["end"],next=e["day"],posted=0,skipped=0,stopped=False)
        if e["kind"]=="Template action":
            plan=plans[e["parent"]]
            if e["data"]["status"]=="Stopped":
                plan.update(stopped=True,next="")
                continue
            plan["posted" if e["data"]["status"]=="Posted" else "skipped"]+=1
            try:
                next_day=due_date(plan["start"],plan["frequency"],plan["posted"]+plan["skipped"])
            except OverflowError:
                next_day=""
            plan["next"]="" if plan["end"] and next_day>plan["end"] else next_day
    return plans


def validated(c,p):
    src=p.get("payload")
    require(isinstance(src,dict) and not src.get("order"),"Choose a new journal, invoice, expense or bill.")
    cmd=choice(src.get("action"),["journal","issue"])
    keep=["action","kind","day","memo","tag"]
    if cmd=="issue":
        keep+="contact due ref currency code bank amount rate quote evidence tax recover".split()
    out={k:src[k] for k in keep if k in src}
    key="lines" if cmd=="journal" else "items"
    if key in src:
        cols=["code","debit","credit","tag"] if cmd=="journal" else ["code","item","qty","price","discount"]
        require(isinstance(src[key],list) and all(isinstance(x,dict) for x in src[key]),"Check the lines.")
        out[key]=[{k:row[k] for k in cols if k in row} for row in src[key]]
    c.db.execute("SAVEPOINT verify_plan")
    try:
        if cmd=="journal":
            c.manual(out)
        else:
            issue(c,out)
    finally:
        c.db.execute("ROLLBACK TO verify_plan")
        c.db.execute("RELEASE verify_plan")
    return out


def dispatch(c,p):
    if p["action"]=="savePlan":
        payload=validated(c,p)
        freq=choice(p.get("frequency"),FREQUENCIES)
        end=day(p["end"]) if p.get("end") else ""
        require(not end or end>=payload["day"],"The last date must be on or after the first date.")
        require(freq=="Once" or payload["kind"]!="Opening","Opening balances cannot repeat.")
        eid=c.event("Template",payload["day"],dict(frequency=freq,end=end,payload=payload),field(p,"name",90))
        return dict(event=eid)
    event=c.get(p.get("id"),"Template")
    info=state([event]+c.events("Template action",event["id"]))[event["id"]]
    when=info["next"]
    require(when and when==p.get("occurrence"),"This occurrence changed. Reopen the schedule.",409)
    key=str(event["id"])+"/"+when
    result={}
    if p["action"]=="postPlan":
        payload=event["data"]["payload"].copy()
        if payload["action"]=="journal":
            journal=c.manual(dict(payload,day=when))
        else:
            if payload.get("due"):
                delta=date.fromisoformat(payload["due"])-date.fromisoformat(payload["day"])
                try:
                    payload["due"]=(date.fromisoformat(when)+delta).isoformat()
                except OverflowError:
                    raise Problem("The next due date is beyond the supported range.")
            payload.update(day=when,ref=field(p,"ref",45))
            result["document"]=issue(c,payload)
            journal=c.get(result["document"],"Invoice","Bill","Expense")["journal"]
        result["journal"]=journal
        data=dict(status="Posted",document=result.get("document"))
    else:
        data=dict(status="Stopped" if p["action"]=="stopPlan" else "Skipped",note=field(p,"note",160))
    result["event"]=c.event("Template action",when,data,key,result.get("journal"),event["id"])
    return result

