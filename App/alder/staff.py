"""Company-private employee records, time approval, leave banks and pay runs.
Optional T4127 regular Canadian payroll with a verified-manual entry path.
"""
from datetime import date
from decimal import Decimal
import re
from .core import (choice, number, require, day, field, money, rounded, REGIONS, rows, find, Problem,
                   decimal_text)
from . import canada,payterms,leave
from .operations import DEDUCTIONS, EMPLOYER, payroll_parts

PRIVATE={"Transfer linked","Transfer employee","Practice payday","Time correction","Payroll clearance","Payroll cheque","Payroll cheque action","Payroll tax setup","Employee","Employment change","Staff grant","Time record","Time decision","Time withdrawal","Leave change",
         "Pay detail","Pay cancellation","Personnel file","Employee memo"}
ACTIONS={"correctTime","advanceLeave","recoverTime","taxSetup","employee","staffGrant","hours","timeDecision","withdrawTime","leave","staffNote","payRun","cancelRun"}
CYCLE={"Weekly":52,"Biweekly":26,"Twice monthly":24,"Monthly":12}
WORK=("regular","overtime","vacation","sick")
ACCRUAL=("vacationCredit","sickCredit")
STATUS=("Active","On leave","Inactive","Terminated")


def today():
    return date.today().isoformat()


def permitted(c,actor=None):
    target=actor or c.user
    if target==c.user and c.info["role"]=="Owner":
        return True
    if target==c.user and c.info["role"] not in ("Bookkeeper","Reviewer"):
        return False
    grants=[x for x in c.events("Staff grant") if x["data"]["user"]==target]
    return bool(grants and max(grants,key=lambda x:x["id"])["data"]["enabled"])


def check(c):
    require(permitted(c),"The owner must grant employee and payroll access for this business.",403)


def grant(c,target,enabled):
    c.allow("Owner")
    require(target!=c.user and type(enabled) is bool,"Choose another member and a valid access level.")
    if enabled:
        r=find(c.db,"SELECT role FROM members WHERE book=? AND actor=?",c.id,target)
        require(r["role"] in ("Reviewer","Bookkeeper"),"Give this member a bookkeeping or review role first.")
    return c.event("Staff grant",today(),dict(user=target,enabled=enabled))


def qty(p,k,signed=False):
    n=money(p.get(k) or "0",zero=True,signed=signed)
    require(abs(n)<=10000000,"Check the number of hours.")
    return n


def employee(c,ident):
    base=c.get(ident,"Employee")
    return max([base]+c.events("Employment change",base["id"]),key=lambda e:e["id"])


def directory(events):
    people={}
    for event in sorted(events,key=lambda e:e["id"]):
        if event["kind"] in ("Employee","Employment change"):
            eid=event["parent"] or event["id"]
            people[eid]=dict(event["data"],id=eid,revision=event["id"])
    return people


def create_or_update(c,p):
    ident=number(p["id"]) if p.get("id") else None
    old=employee(c,ident) if ident else None
    if old:
        require(number(p.get("version"))==old["id"],"This profile changed. Reopen it before editing.",409)
    code=field(p,"code",25).upper()
    require(re.fullmatch("[A-Z0-9][A-Z0-9._-]*",code),"Employee number can contain letters, numbers, dots and hyphens.")
    country=c.info["country"]
    info={k:field(p,k,160,True) for k in ("preferred","middle","pronouns","email","phone","mobile","street","unit","city",
        "postal","homeRegion","homeCountry","emergencyName","emergencyPhone","relationship","job","department","manager",
        "location","costCentre","locality","provider","classification","benefitPlan","notes","filingStatus","taxLocality")}
    info.update(code=code,first=field(p,"first",60),last=field(p,"last",80),
                region=choice(p.get("region"),REGIONS[country],"employment region"),
                hire=day(p.get("hire")),status=choice(p.get("status"),STATUS,"employment status"),
                category=choice(p.get("category"),["Full-time","Part-time","Temporary","Seasonal","Casual"]),
                basis=choice(p.get("basis"),["Hourly","Salary"]),cycle=choice(p.get("cycle"),CYCLE),
                method=choice(p.get("method"),["Cheque","Check","Direct deposit","Cash","Other"]),
                rate=money(p.get("rate")),otRate=money(p.get("otRate") or "0",zero=True),
                standard=qty(p,"standard"),vacationCredit=qty(p,"vacationCredit"),sickCredit=qty(p,"sickCredit"))
    for key in ("end","birth","federalForm","regionalForm","reviewDate"):
        info[key]=day(p[key]) if p.get(key) else ""
    for key in ("govLast","bankLast"):
        val=field(p,key,4,True)
        require(not val or re.fullmatch("[0-9]{4}",val),"Use the last four digits only. Never enter a full ID or bank number.")
        info[key]=val
    require(not info["birth"] or info["birth"]<info["hire"],"Check birth and hire dates.")
    require(not info["email"] or re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",info["email"]),"Check the email address.")
    require(not info["end"] or info["end"]>=info["hire"],"The last work date must follow the hire date.")
    require(info["status"]!="Terminated" or info["end"],"Enter the last work date for a terminated employee.")
    payterms.save(c,ident,old,info,p)
    if old:
        require(old["data"]["code"]==code,"The employee number is permanent.")
        for k in ("openingVacation","openingSick"):
            info[k]=old["data"][k]
        if info["hire"]!=old["data"]["hire"] or info["end"]!=old["data"]["end"]:
            _,time,_=state(c.events())
            bad=[t["day"] for t in time.values() if t["staff"]==ident and t["status"]!="Rejected"
                 and (t["day"]<info["hire"] or (info["end"] and t["day"]>info["end"]))]
            require(not bad,"These service dates exclude recorded time. Review the following dates first: "+", ".join(bad[:8]))
        for e in c.events(parent=ident):
            if e["kind"]=="Pay detail":
                require(info["hire"]<=e["data"]["start"] and (not info["end"] or e["data"]["end"]<=info["end"]),
                        "The new dates would exclude an existing pay statement.")
        info["change"]=field(p,"change",140)
        return c.event("Employment change",today(),info,parent=ident)
    info.update(openingVacation=qty(p,"openingVacation"),openingSick=qty(p,"openingSick"))
    eid=c.event("Employee",today(),info,ref=code)
    if p.get("fromTransfer"):
        c.allow("Owner")
        item=c.get(p["fromTransfer"],"Transfer employee")
        c.event("Transfer linked",today(),dict(employee=eid),ref=str(item["id"]),parent=item["id"])
    return eid


def state(events,cutoff=None):
    people=directory(events)
    hours,paid,decisions={},set(),{}
    cancelled={e["data"]["detail"] for e in events if e["kind"]=="Pay cancellation"}
    leave.apply(people,events,cutoff or today())
    for e in events:
        k,d=e["kind"],e["data"]
        if k=="Time record":
            hours[e["id"]]=dict(d,id=e["id"],day=e["day"],staff=e["parent"])
        elif k=="Time correction":
            hours[e["parent"]].update(**d["after"],correction=e["id"],correctedOn=e["day"],correctionReason=d["reason"])
        elif k in ("Time decision","Time withdrawal"):
            decisions[e["parent"]]=d["decision"]
        elif k=="Pay detail" and e["id"] not in cancelled:
            paid.update(d["times"])

    for ident,t in hours.items():
        t["status"]="Paid" if ident in paid else decisions.get(ident,"Pending")
    return people,hours,cancelled


def active_at(d,start,end):
    require(d["hire"]<=start and (not d["end"] or end<=d["end"]),"Keep the work period inside the employee's service dates.")


def record(c,p):
    action=p["action"]
    ident=number(p.get("id"))
    if action=="correctTime":
        c.allow("Reviewer","Owner")
        row=state(c.events())[1].get(ident)
        require(row and row["status"]=="Approved","Select approved hours that have not been paid.")
        require(str(row.get("correction",0))==str(p.get("version",0)),"This shift has changed. Reopen it before correcting.",409)
        when=day(p.get("day"))
        require(when>c.info["locked"] and when>=max(row["day"],row.get("correctedOn","")),"Choose a correction date in an open period on or after the shift.")
        before={k:row[k] for k in WORK}
        after={k:qty(p,k) for k in WORK}
        require(0<sum(after.values())<=2400 and after!=before,"Enter a revised shift of up to 24 hours.")
        require(p.get("confirmed")=="yes","Verify the corrected time against the original record.")
        return c.event("Time correction",when,dict(before=before,after=after,workDay=row["day"],reason=field(p,"reason",220),
                        staff=row["staff"],lock=c.info["locked"],prior=row.get("correction"),decision="Approved",
                        originalApproval=next((x["id"] for x in c.events("Time decision",ident) if x["data"]["decision"]=="Approved"),None)),parent=ident)
    if action=="withdrawTime":
        row=c.get(ident,"Time record")
        require(row["day"]>c.info["locked"],"This work date is locked.")
        item=state(c.events())[1][ident]
        require(item["status"]=="Approved","Only approved, unpaid hours can be withdrawn.")
        return c.event("Time withdrawal",today(),dict(decision="Rejected",note=field(p,"note",220)),str(ident),parent=ident)
    if action in ("timeDecision","recoverTime"):
        hours=c.get(ident,"Time record")
        recovered=action=="recoverTime"
        if recovered:
            c.allow("Owner","Reviewer")
            require(hours["day"]<=c.info["locked"] and p.get("confirmed")=="yes",
                    "Confirm the recovery of pending time inside the existing lock.")
            require(state(c.events())[1][ident]["status"]=="Pending","Only unresolved time is eligible.")
            field(p,"note",220)
        else:
            require(hours["day"]>c.info["locked"],"This time record is locked. An authorized payroll reviewer can use Recover time.")
        decision=choice(p.get("decision"),("Approved","Rejected"))
        require(not c.events("Time decision",ident),"This time record has already been reviewed.")
        data=dict(decision=decision,note=field(p,"note",220,True))
        if recovered:
            data.update(recovered=True,lock=c.info["locked"],workDay=hours["day"])
        return c.event("Time decision",today(),data,str(ident),parent=ident)
    current=employee(c,ident)["data"]
    when=day(p.get("day"))
    if action=="staffNote":
        return c.event("Employee memo",when,dict(note=field(p,"note",1200),topic=field(p,"topic",70)),parent=ident)
    require(when>c.info["locked"],"This period is locked.")
    if action=="leave":
        final=bool(current["end"] and when>current["end"])
        require(when>=current["hire"],"Use the hire date or later. Review opening hours on the employee file.")
        if final:
            c.allow("Owner","Reviewer")
            require(p.get("final")=="yes","Confirm a final leave settlement and give supporting evidence after employment ends.")
        bank=choice(p.get("bank"),("sick","vacation"))
        amount=qty(p,"hours",True)
        person=state(c.events(),when)[0][ident]
        require(amount and (amount>0 or person[bank+"Minimum"]+amount>=0),"Check the adjustment against the available leave.")
        return c.event("Leave change",when,dict(bank=bank,hours=amount,note=field(p,"note",220),final=final),parent=ident)
    active_at(current,when,when)
    require(current["status"]!="Inactive","This employee is inactive.")
    d={k:qty(p,k) for k in WORK}
    require(0<sum(d.values())<=2400,"Daily hours must be above zero and no more than 24.")
    _,hours,cancelled=state(c.events())
    same=[t for t in hours.values() if t["staff"]==ident and t["day"]==when and t["status"]!="Rejected"]
    tag=field(p,"tag",60,True)
    require(not same or tag and all(t["tag"] and tag.casefold()!=t["tag"].casefold() for t in same),
            "A time record already exists for that date. Use a different project tag on each shift.")
    require(sum(d.values())+sum(t[k] for t in same for k in WORK)<=2400,"Combined daily hours cannot exceed 24.")
    require(not any(x["id"] not in cancelled and x["data"]["start"]<=when<=x["data"]["end"]
                    for x in c.events("Pay detail",ident)),"A posted pay period covers this date.")
    d.update(tag=field(p,"tag",60,True),note=field(p,"note",220,True))
    return c.event("Time record",when,d,parent=ident)


def scaled(value,units):
    return rounded(Decimal(value)*units/100)


def earnings(person,entries,row,country,terms,periods=None):
    hours={k:sum(t[k] for t in entries) for k in WORK}
    segments=payterms.split_hours(terms,entries)
    total=lambda k:sum(x[k] for x in segments)
    base=total("base") if person["basis"]=="Hourly" else rounded(Decimal(person["rate"])/(periods or CYCLE[person["cycle"]]))
    wages=dict(base=base,otPay=total("otPay"),leavePay=total("leavePay"),
               otherPay=money(row.get("otherPay") or "0",zero=True),
               adjustment=money(row.get("adjustment") or "0",zero=True,signed=True))
    if person.get("exception"):
        require((person["exception"]=="adjust")==bool(wages["adjustment"]),
                "Enter a nonzero salary adjustment for adjusted pay. Leave the adjustment blank for a full cycle.")
    gross=sum(wages.values())
    require(0<gross<=999_999_999_999,"Gross earnings must be positive. Check approved time and adjustments.")
    deductions=payroll_parts(row,"employee",DEDUCTIONS[country])
    contributions=payroll_parts(row,"employer",EMPLOYER[country])
    require(not (any(x.get("CPP") for x in (deductions,contributions)) and
                 any(x.get("QPP") for x in (deductions,contributions))),"Check pension jurisdiction for this employee.")
    withheld,extra=sum(deductions.values()),sum(contributions.values())
    require(withheld<gross,"Employee deductions must be less than gross earnings.")
    credits={k:qty(row,k) if k in row else person[k] for k in ACCRUAL}
    for bank in ("vacation","sick"):
        require(person[bank+"Minimum"]+credits[bank+"Credit"]>=hours[bank],"Insufficient "+bank+" hours on the pay date or after scheduled movements. Review leave or approve a dated advance.")
    return dict(**wages,**hours,**credits,rateSegments=segments,payTerms=terms,periodChoice=person.get("exception",""),gross=gross,withheld=withheld,extra=extra,net=gross-withheld,
                employee=deductions,employer=contributions,times=[t["id"] for t in entries])


def prepare_run(c,p):
    check(c)
    start,end,when=day(p.get("start")),day(p.get("end")),day(p.get("day"))
    require(start<=end<=when,"Use a pay date on or after the end of the work period.")
    require(when>c.info["locked"],"The pay date is locked.")
    bank=c.account(p.get("bank"),controls=["bank"])
    staff=p.get("staff")
    require(isinstance(staff,list) and 0<len(staff)<=40,"Select 1 to 40 employees.")
    events=c.events()
    people,times,cancelled=state(events,when)
    ids=set()
    details=[]
    for row in staff:
        require(isinstance(row,dict),"Check the employee selection.")
        ident=number(row.get("id"))
        require(ident in people and ident not in ids,"Select each employee once from this company.")
        ids.add(ident)
        person=people[ident]
        require(person["status"]!="Inactive","An inactive employee was selected.")
        require(person["revision"]==number(row.get("version")),"An employee profile has changed. Reopen payroll.",409)
        active_at(person,start,end)
        replacements=[]
        for e in events:
            if e["kind"]=="Pay detail" and e["parent"]==ident and e["id"] in cancelled and not (end<e["data"]["start"] or start>e["data"]["end"]):
                cancel=next(x for x in events if x["kind"]=="Pay cancellation" and x["data"]["detail"]==e["id"])
                require(when>=cancel["day"],"Replacement payroll would overlap the original pay. Use "+cancel["day"]+" or later, when the reversal is recorded.")
                replacements.append(dict(original=e["id"],reversal=cancel["id"],reversedOn=cancel["day"]))
            if e["kind"]=="Pay detail" and e["parent"]==ident and e["id"] not in cancelled:
                require(end<e["data"]["start"] or start>e["data"]["end"],"This pay period overlaps an existing payment for "+person["code"]+".")
        period=[t for t in times.values() if t["staff"]==ident and start<=t["day"]<=end and t["status"]!="Rejected"]
        require(all(t["status"]=="Approved" for t in period),"Review pending time first for "+person["code"]+".")
        require(all(t.get("correctedOn","")<=when for t in period),"Choose a payday on or after the latest time correction.")
        auto=choice(row.get("calc","manual"),["manual","cra"])=="cra"
        person,terms=payterms.select(events,person,start,end,row,auto)
        config=canada.configuration(events,ident,when) if auto else None
        if auto:
            require(number(row.get("setupVersion"))==config["id"],"A tax setup changed. Reopen payroll.")
        earlier=[x["data"] for x in events if x["kind"]=="Pay detail" and x["parent"]==ident and x["id"] not in cancelled
                 and x["data"]["end"]<start and not payterms.normal(person["cycle"],x["data"]["start"],x["data"]["end"])
                 and payterms.normal(person["cycle"],x["data"]["start"],end)]
        if earlier:
            previous={k:sum(d[k] for d in earlier) for k in ACCRUAL}
            if any(previous.values()) and row.get("leavePolicy")!="perRun":
                for k in ACCRUAL:
                    remaining=max(0,person[k]-previous[k])
                    require(k not in row or qty(row,k)<=remaining,
                            "This cycle already earned "+decimal_text(previous["vacationCredit"])+" vacation and "+decimal_text(previous["sickCredit"])+" sick hours. Reduce credits or confirm per-run accrual.")
                    row={**row,k:row.get(k,decimal_text(remaining))}
        d=earnings(person,period,row,c.info["country"],terms,config["data"]["periods"] if auto else None)
        if earlier:
            d.update(priorCycleCredits=previous,leavePolicy="perRun" if row.get("leavePolicy")=="perRun" else "cycle")
        if auto:
            canada.calculate(c,events,person,when,row,d,config,cancelled)
        else:
            require(not canada.amount(row,"benefit"),"Taxable non-cash benefits entered here require automatic payroll.")
        if replacements:
            d["replaces"]=replacements
        d["leaveReview"]={k:dict(person[k+"Ledger"],after=person[k+"Balance"]+d[k+"Credit"]-d[k]) for k in ("vacation","sick")}
        d.update(staff=ident,version=person["revision"],code=person["code"],name=person["first"]+" "+person["last"],
                 department=person["department"],method=person["method"],region=person["region"],
                 start=start,end=end,cycle=person["cycle"],basis=person["basis"],rate=person["rate"],otRate=person["otRate"],
                 note=field(row,"note",180,True),tag=field(row,"tag",60,True) or person["costCentre"][:60])
        if d["adjustment"] or d["otherPay"]:
            require(d["note"],"Explain any earnings adjustment or additional pay.")
        details.append(d)
    summary={key:sum(d[key] for d in details) for key in ("gross","net","extra","withheld")}
    for key in ("employee","employer"):
        summary[key]={name:sum(d[key].get(name,0) for d in details) for name in sorted({n for d in details for n in d[key]})}
    summary.update(name="Employee payroll",start=start,end=end,bank=bank,count=len(details))
    return summary,details


def post_run(c,p):
    ref=field(p,"ref",45)
    require(p.get("verified")=="yes","Verify payroll deductions and employer amounts against the approved payroll register.")
    summary,details=prepare_run(c,p)
    lines=[]
    for d in details:
        lines.extend([("5500",d["gross"],d["tag"]),("5510",d["extra"],d["tag"])])
    lines.append(("2200",-summary["withheld"]-summary["extra"],""))
    paper=[d for d in details if d["method"] in ("Cheque","Check")]
    bank=summary["bank"]
    # Each cheque clears on its own date. Other methods retain the batch settlement.
    lines.extend((bank,-d["net"],"") for d in paper)
    electronic=summary["net"]-sum(x["net"] for x in paper)
    if electronic:
        lines.append((bank,-electronic,""))
    j=c.post(p["day"],ref+" · Employee payroll","Payroll",[x for x in lines if x[1]])
    bank_lines=rows(c.db,"SELECT id,amount FROM lines WHERE journal=? AND code=? ORDER BY id",j,bank)
    for d,line in zip(paper,bank_lines):
        require(-line["amount"]==d["net"],"Review the payroll bank allocation.")
        d["bankLine"]=line["id"]
    batch=c.event("Payroll",p["day"],summary,ref,j)
    for d in details:
        c.event("Pay detail",p["day"],dict(d,batch=batch),journal=j,parent=d["staff"])
    return dict(journal=j,event=batch,summary=summary,details=details)


def cancel_run(c,p):
    c.allow("Owner","Reviewer")
    e=c.get(p.get("id"),"Payroll")
    from .cheques import require_voided
    require_voided(c,e["journal"])
    when=day(p.get("day"))
    events=c.events()
    voided={x["data"].get("voidOf") for x in events if x["kind"]=="Payroll"}
    reason=field(p,"reason",180)
    require(when>=e["day"] and not e["data"].get("voidOf") and e["id"] not in voided,
            "Choose an active original payroll and a reversal date on or after payday.")
    require(not any(x["kind"]=="Remittance" and (x["id"]>e["id"] or x["day"]>=e["day"]) for x in events),
            "This payroll may have been remitted. Review remittances before correction.")
    require(not any(x["id"]>e["id"] and x["kind"]=="Payroll" and
        (x["data"].get("voidOf") and x["day"]>when or not x["data"].get("voidOf") and x["id"] not in voided) for x in events),
        "Reverse only the latest active run first. Use a date on or after later reversals.")
    require(not rows(c.db,"SELECT 1 FROM matches m JOIN lines l ON l.id=m.line WHERE l.journal=?",e["journal"]),
            "This payroll is reconciled. Review the bank statement first.")
    original=rows(c.db,"SELECT code,amount,tag FROM lines WHERE book=? AND journal=?",c.id,e["journal"])
    ref=field(p,"ref",60)
    j=c.post(when,ref+" · Reverse employee payroll","Payroll",[(x["code"],-x["amount"],x["tag"]) for x in original],reversal=e["journal"])
    summary=dict(e["data"],voidOf=e["id"],name="Payroll reversal",reason=reason)
    for k in ("gross","extra","net","withheld"):
        summary[k]=-summary[k]
    for k in ("employee","employer"):
        summary[k]={name:-v for name,v in summary[k].items()}
    key=c.event("Payroll",when,summary,ref,j,parent=e["id"])
    for x in c.events("Pay detail"):
        if x["data"]["batch"]==e["id"]:
            c.event("Pay cancellation",when,dict(detail=x["id"],reason=field(p,"reason",180)),str(x["id"]),j,x["parent"])
    people,_,_=state(c.events(),when)
    affected={d["parent"] for d in c.events("Pay detail") if d["data"]["batch"]==summary["voidOf"]}
    require(all(min(x["vacationMinimum"],x["sickMinimum"])>=0 for x in people.values() if x["id"] in affected),"Reversal would overdraw a leave bank.")
    return dict(journal=j,event=key)


def dispatch(c,p):
    check(c)
    a=p["action"]
    if a=="advanceLeave":
        return leave.advance(c,p)
    if a=="taxSetup":
        return {"event":canada.setup(c,p)}
    if a=="payRun":
        return post_run(c,p)
    if a=="cancelRun":
        return cancel_run(c,p)
    if a=="staffGrant":
        return {"event":grant(c,number(p.get("user")),p.get("enabled"))}
    return {"event":create_or_update(c,p) if a=="employee" else record(c,p)}


def expose(c,events,people,report,start,end):
    access=permitted(c)
    if not access:
        for k in ("Payroll components","Payroll register"):
            report["reports"].pop(k,None)
        clean=[]
        for x in events:
            if x["kind"] in PRIVATE:
                continue
            if x["kind"]=="Payroll":
                x=dict(x,data={"name":"Payroll","gross":x["data"]["gross"],"net":x["data"]["net"]})
            clean.append(x)
        return clean,{"staffAccess":False,"staff":[],"timeRows":[],"cancelled":[]}
    if c.info["role"]=="Owner":
        for m in people:
            m["staffAccess"]=permitted(c,m["id"])
    directory_now,hours,cancelled=state(events,end)
    pay=[]
    time=[]
    byid={e["id"]:e for e in events}
    ytd={}
    for e in events:
        if e["kind"] not in ("Pay detail","Pay cancellation") or e["day"]>end:
            continue
        sign=1 if e["kind"]=="Pay detail" else -1
        d=e["data"] if sign==1 else byid[e["data"]["detail"]]["data"]
        amounts=[sign*d[k] for k in ("gross","withheld","extra","net")]
        if e["day"]>=start:
            pay.append([e["day"],d["code"],d["name"],d["start"],d["end"],d["region"],*amounts,e["journal"]])
        if e["day"][:4]==end[:4]:
            rec=ytd.setdefault(d["code"],[d["code"],d["name"],0,0,0,0])
            for i,value in enumerate(amounts):
                rec[i+2]+=value
    void_at_cutoff={e["data"]["detail"] for e in events if e["kind"]=="Pay cancellation" and e["day"]<=end}
    paid_at_cutoff={i for e in events if e["kind"]=="Pay detail" and e["day"]<=end and e["id"] not in void_at_cutoff for i in e["data"]["times"]}
    decisions_at_cutoff={e["parent"]:e["data"]["decision"] for e in events if e["day"]<=end and e["kind"] in ("Time decision","Time withdrawal")}
    for t in hours.values():
        if start<=t["day"]<=end:
            person=directory_now[t["staff"]]
            time.append([t["day"],person["code"],person["first"]+" "+person["last"],t["tag"],*[decimal_text(t[k]) for k in WORK],
                "Paid" if t["id"] in paid_at_cutoff else decisions_at_cutoff.get(t["id"],"Pending"),t["status"]])
    report["reports"].update({
      "Employee earnings":dict(columns="Date|Employee|Name|From|Through|Region|Gross|Deductions|Employer|Net|Journal".split("|"),rows=pay,note="Employee runs and dated corrections. Group-only journals are separate."),
      "Employee year to date":dict(columns="Employee|Name|Gross|Deductions|Employer|Net".split("|"),rows=list(ytd.values()),note="Posted pay dates from 1 January through the report cutoff. Excludes unallocated payroll journals."),
      "Timesheets":dict(columns="Date|Employee|Name|Project|Regular|OT|Vacation|Sick|At cutoff|Current status".split("|"),rows=time,note="Hours reflect current corrections for the work dates shown. At cutoff uses dated decisions, payments and reversals through the selected end date."),
      "Leave balances":dict(columns="Employee|Name|Vacation hours|Sick hours".split("|"),rows=[[p["code"],p["first"]+" "+p["last"]+(" (former)" if p["end"] and p["end"]<end else ""),decimal_text(p["vacationBalance"]),decimal_text(p["sickBalance"])] for p in directory_now.values() if p["hire"]<=end],note="Hours at the report cutoff. Future adjustments and later pay do not count.")
    })
    from .detail import staff_schedules
    staff_schedules(report,events,directory_now,start,end)
    if c.info["country"]=="CA":
        rows_out=[]
        for e in events:
            if e["kind"] not in ("Pay detail","Pay cancellation") or not start<=e["day"]<=end:
                continue
            sign=1 if e["kind"]=="Pay detail" else -1
            d=e["data"] if sign==1 else byid[e["data"]["detail"]]["data"]
            x=d.get("cra")
            if not x:
                continue
            rows_out.append([e["day"],d["code"],d["region"],str(x["edition"]),x["fingerprint"][:12],sign*d["gross"],
                *[sign*d["employee"][k] for k in ("Federal","Provincial","CPP","CPP2","EI")],sign*d["employer"]["EI"],sign*d["net"],e["journal"]])
        report["reports"]["Canadian deductions"]=dict(columns="Date|Employee|Region|Edition|Table ID|Gross|Federal|Provincial|CPP|CPP2|EI|Employer EI|Net|Journal".split("|"),
            rows=rows_out,note="Individual automatic calculations and reversals only. Federal includes extra tax. All amounts in CAD.")
        report["moneyColumns"]=sorted(set(report["moneyColumns"])|{"Federal","Provincial","CPP","CPP2","EI","Employer EI"})
    return events,{"staffAccess":True,"staff":list(directory_now.values()),"timeRows":list(hours.values()),"cancelled":list(cancelled)}
