"""Pay-date leave. Signed movements are grouped by effective date, including reversals."""
from collections import defaultdict
from .core import field, number, day, money, require


def apply(people,events,cutoff):
    days=defaultdict(lambda:defaultdict(lambda:[0,0]))
    details={e["id"]:e["data"] for e in events if e["kind"]=="Pay detail"}
    for e in events:
        ident=e["parent"]
        if ident not in people:
            continue
        t,d=e["kind"],e["data"]
        if t=="Leave change":
            days[ident,d["bank"]][e["day"]][0]+=d["hours"]
        elif t in ("Pay detail","Pay cancellation"):
            sign=1
            if t=="Pay cancellation":
                d=details[d["detail"]]
                sign=-1
            for bank in ("vacation","sick"):
                mov=days[ident,bank][e["day"]]
                mov[0]+=sign*d[bank+"Credit"]
                mov[1]+=sign*d[bank]
    for ident,p in people.items():
        for bank in ("vacation","sick"):
            opening=p["opening"+bank.capitalize()]
            if cutoff<p["hire"]:
                opening=0
            net=opening
            earned=used=0
            future=[]
            for date,(credit,taken) in sorted(days[ident,bank].items()):
                if date<=cutoff:
                    earned+=credit
                    used+=taken
                else:
                    future.append(credit-taken)
            net+=earned-used
            current=low=net
            for movement in future:
                current+=movement
                low=min(low,current)
            p[bank+"Balance"]=net
            p[bank+"Minimum"]=low
            p[bank+"Ledger"]=dict(asOf=cutoff,opening=opening,earned=earned,used=used,available=net,
                                  scheduled=current-net)


def advance(c,p):
    """Move part of a dated positive adjustment forward and offset it on the award date."""
    c.allow("Owner","Reviewer")
    award=c.get(number(p.get("id")),"Leave change")
    source=award["data"]
    when=day(p.get("day"))
    require(c.info["locked"]<when<award["day"] and source["hours"]>0 and "awardId" not in source,
            "Choose an open date before a positive leave award.")
    ident=award["parent"]
    from .staff import employee,active_at
    active_at(employee(c,ident)["data"],when,when)
    used=sum(x["data"]["hours"] for x in c.events("Leave change",ident)
             if x["data"].get("awardId")==award["id"] and x["data"]["hours"]>0)
    hours=money(p.get("hours"))
    require(hours<=source["hours"]-used,"The requested advance exceeds the remaining leave award.")
    require(p.get("confirmed")=="yes","Verify the leave policy and confirm the advance.")
    reason=field(p,"note",210)
    data=dict(bank=source["bank"],awardId=award["id"],hours=hours,note="Advance / "+reason)
    ref=c.event("Leave change",when,data,parent=ident)
    c.event("Leave change",award["day"],dict(data,hours=-hours,advanceId=ref,note="Offset / "+reason),parent=ident)
    return {"event":ref}
