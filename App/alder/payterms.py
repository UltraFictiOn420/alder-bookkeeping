"""Dated compensation. A legacy profile is the opening rate for unposted work."""
from datetime import date, timedelta
from decimal import Decimal
from .core import day, field, require, rounded

KEYS=("rate","otRate","cycle","basis")


def history(events,ident):
    versions=sorted((e for e in events if e["id"]==ident or
                     e["kind"]=="Employment change" and e["parent"]==ident),key=lambda e:e["id"])
    result=[]
    for v in versions:
        d=v["data"]
        if "effectiveFrom" not in d:
            result=[]  # Old versions had no rate dates. Preserve their last known terms.
        elif not d["effectiveFrom"]:
            continue
        result.append(dict({k:d[k] for k in KEYS},fromDay=d.get("effectiveFrom") or d["hire"],source=v["id"]))
    return sorted(result,key=lambda s:(s["fromDay"],s["source"]))


def save(c,ident,previous,info,p):
    if not previous:
        info["effectiveFrom"]=info["hire"]
        return
    old=previous["data"]
    changed=any(old[k]!=info[k] for k in KEYS)
    info["effectiveFrom"]=""
    if info["hire"]!=old["hire"]:
        recorded=history(c.events(),ident)
        require(all(x["fromDay"]>=info["hire"] for x in recorded[1:]),
                "This hire date would exclude a scheduled pay rate. Check the pay history.")
    if not changed:
        require(not p.get("effectiveFrom"),"Clear the pay change date or change a rate, pay basis or frequency.")
        return
    require(p.get("effectiveFrom"),"Set the date the new pay terms take effect.")
    effective=day(p["effectiveFrom"])
    require(effective>=info["hire"] and (not info["end"] or effective<=info["end"]),
            "Use an effective date inside the employee’s service dates.")
    events=c.events()
    terms=history(events,ident)
    require(len(terms)==1 or effective>=terms[-1]["fromDay"],
            "A later rate is already scheduled. Review the rate history before making an earlier change.")
    removed={x["data"]["detail"] for x in events if x["kind"]=="Pay cancellation"}
    require(not any(x["kind"]=="Pay detail" and x["parent"]==ident and x["id"] not in removed
                    and x["data"]["end"]>=effective for x in events),
            "This rate would affect posted pay. Choose a later date and use a reviewed correction for earlier pay.")
    info["effectiveFrom"]=effective


def normal(cycle,start,end):
    a,b=date.fromisoformat(start),date.fromisoformat(end)
    if cycle in ("Weekly","Biweekly"):
        return (b-a).days+1==(7 if cycle=="Weekly" else 14)
    if a.month!=b.month or a.year!=b.year:
        return False
    last=(b+timedelta(days=1)).day==1
    if cycle=="Monthly":
        return a.day==1 and last
    return (a.day==1 and b.day==15) or (a.day==16 and last)


def select(events,person,start,end,row,auto):
    terms=history(events,person["id"])
    terms[0]["fromDay"]=person["hire"]
    by_day={x["fromDay"]:x for x in terms}
    initial=by_day[max(k for k in by_day if k<=start)]
    applicable=[initial]+[by_day[k] for k in sorted(by_day) if start<k<=end]
    effective=dict(person,**{k:initial[k] for k in KEYS})
    require(all(x["basis"]==initial["basis"] and x["cycle"]==initial["cycle"] for x in applicable),
            "Pay basis or frequency changed inside this period. Split it at the effective date.")
    if initial["basis"]=="Salary":
        split=len({x["rate"] for x in applicable})>1
        irregular=not normal(initial["cycle"],start,end)
        if irregular or split:
            require(not auto,"This is an irregular salary period. Select a verified manual register and review gross pay.")
            require(row.get("periodChoice") in ("full","adjust") and field(row,"note",180,True),
                    "Review the irregular salary period. Confirm full pay or adjust it and record a reason.")
            require(not split or row["periodChoice"]=="adjust",
                    "A salary changed mid-period. Enter the reviewed adjustment to the starting salary or split the period.")
            effective["exception"]=row["periodChoice"]
    return effective,applicable


def split_hours(terms,entries):
    segments=[]
    for i,t in enumerate(terms):
        chosen=[x for x in entries if t["fromDay"]<=x["day"] and
                (i+1==len(terms) or x["day"]<terms[i+1]["fromDay"])]
        if not chosen:
            continue
        hours={k:sum(x[k] for x in chosen) for k in ("regular","overtime","vacation","sick")}
        require(not hours["overtime"] or t["otRate"]>0,
                "A reviewed overtime rate is missing for a day worked. Check the employee’s pay terms.")
        calc=lambda k,n:rounded(Decimal(t[k])*n/100)
        hourly=t["basis"]=="Hourly"
        segments.append(dict(t,**hours,base=calc("rate",hours["regular"]) if hourly else 0,
                 leavePay=calc("rate",hours["vacation"]+hours["sick"]) if hourly else 0,
                 otPay=calc("otRate",hours["overtime"])))
    return segments

