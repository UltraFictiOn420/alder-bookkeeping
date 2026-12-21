"""Fictional semi-monthly registers. The ordinary pay-run engine owns all postings."""
from calendar import monthrange
from datetime import date, timedelta
from . import canada, rates, staff
from .core import require, Problem, decimal_text, number


def profile(d,i,hire):
    first=d["team"][i][0].split()[0]
    n=d["seq"]
    usa=d["country"]=="US"
    prefix=d["prefix"]
    phone=lambda x:f'{d["area"]}-555-01{(n*5+i+x)%100:02}'
    return dict(middle=["Lee","Robin","Alex","Quinn","Ray"][i],preferred=first,
        birth=f'{hire.year-[36,30,29,22,23][i]}-{3+i:02}-{11+n:02}',phone=phone(0),mobile=phone(10),
        unit="Unit "+str(2+n+i),street=str(112+i*13+n)+" Mockingbird Lane",postal="00000" if usa else "A0A 0A0",
        city=d["city"],homeRegion=d["region"],region=d["region"],homeCountry=d["country"],
        email=first.lower().translate(str.maketrans("éÉ","eE"))+"@"+prefix.lower()+".example",
        emergencyName=["Parker Lin","Riley Singh","André Reed","Cameron Patel","Jordan Wood"][i],
        relationship=["Partner","Sibling","Friend","Parent","Sibling"][i],emergencyPhone=phone(20),
        classification="Supervisory staff" if i<2 else "Hourly staff",location=d["city"]+" • "+("Office" if i<2 else "Operations"),
        locality=d["city"],taxLocality=d["region"],benefitPlan="Flex essentials" if i==3 else "Standard health and dental",
        federalForm=hire.isoformat(),regionalForm=hire.isoformat(),filingStatus="Training elections on file",
        govLast=str(4000+n*13+i),bankLast="" if i==3 else str(7600+n*11+i),
        method=("Check" if usa else "Cheque") if i==3 else "Direct deposit",
        provider=prefix+" payroll • fictional register")


def setup_elections(c,people,when):
    if c.info["country"]!="CA" or c.info["region"]=="QC":return
    versions=rates.versions(c.events())
    if not any(t["day"]<=when<=t["until"] for t,_ in versions.values()):return
    done={x["parent"] for x in c.events("Payroll tax setup") if x["day"][:4]==when[:4]}
    for emp,rev,p in people:
        if emp in done or p["hire"]>when:continue
        canada.setup(c,dict(id=emp,day=when,periods="24",cppStatus="Standard",eiStatus="Standard",
            checked="yes",note="Fictional training election. Standard claims, no payroll before the sample ledger this year."))


def pay_row(c,i,emp,rev,p,when,events):
    # Fixed fictional register amounts for the exercise. They are not jurisdictional rates.
    row=dict(id=emp,version=rev,tag=p["costCentre"],note="Fictional teaching register")
    benefit=["49","39","32","6","24"][i]
    company=["74","62","50","9","35"][i]
    emp_parts={"Benefits":benefit}
    firm_parts={"Other":company}
    taxable=[295,218,168,8,107][i]
    if c.info["country"]=="CA":
        setup=[x for x in events if x["kind"]=="Payroll tax setup" and x["parent"]==emp
               and x["day"]<=when and x["day"][:4]==when[:4]]
        cancelled={x["data"]["detail"] for x in events if x["kind"]=="Pay cancellation"}
        if setup and any(e["kind"]=="Pay detail" and e["id"] not in cancelled and e["parent"]==emp and
                         max(x["day"] for x in setup)<=e["day"]<=when and not e["data"].get("cra") for e in events):
            setup=[]
        if setup and any(t["day"]<=when<=t["until"] for t,_ in rates.versions(events).values()):
            row.update(calc="cra",setupVersion=max(setup,key=lambda x:(x["day"],x["id"]))["id"])
        else:
            qc=p["region"]=="QC"
            pension="QPP" if qc else "CPP"
            emp_parts.update(Federal=str(taxable),Provincial=str([166,130,96,5,60][i]),EI=str([46,38,34,4,23][i]))
            emp_parts[pension]=str([169,145,118,11,80][i])
            firm_parts.update({pension:emp_parts[pension],"EI":str([65,53,48,6,32][i])})
            if qc:
                emp_parts["QPIP"]=str([14,11,9,1,7][i])
                firm_parts["QPIP"]=str([18,14,12,2,9][i])
    else:
        emp_parts.update({"Federal":str(taxable),"Social Security":str([178,141,117,12,87][i]),
                "Medicare":str([42,33,27,3,20][i])})
        if p["region"]!="WA":emp_parts["State"]=str([93,79,67,4,50][i])
        firm_parts.update({"Social Security":emp_parts["Social Security"],"Medicare":emp_parts["Medicare"],
                           "FUTA":str([7,6,5,1,4][i]),"SUTA":str([29,24,21,3,16][i])})
    return dict(row,employee=emp_parts,employer=firm_parts)


def shift(c,emp,d,h,project,ot=0,vac=0,sick=0,approve=True):
    t=c.event("Time record",d.isoformat(),dict(regular=h*100,overtime=ot*100,vacation=vac*100,sick=sick*100,
       tag=project,note="Vacation approved" if vac else "Sick leave" if sick else "Weekend shift" if d.weekday()==5 else "Shift log"),parent=emp)
    if approve:
        c.event("Time decision",d.isoformat(),dict(decision="Approved",note="Checked against the shift log"),str(t),parent=t)
    return t


def roster(c,people,start,end,tag,m=6,existing=None):
    existing=existing or set()
    for i,(emp,_,p) in enumerate(people):
        if p["hire"]>start.isoformat():continue
        d=start
        while d<=end:
            work=d.weekday()==5 if i==3 else d.weekday()<5
            if work and (emp,d.isoformat()) not in existing:
                first=d==next(start+timedelta(days=k) for k in range(3) if (start+timedelta(days=k)).weekday()<5)
                vac=i==2 and first and m in (2,6) and start.day==1
                sick=i==1 and first and m in (3,6) and start.day==1
                ot=1 if i==2 and d.weekday()==4 and not vac else 0
                shift(c,emp,d,0 if vac or sick else 6 if i==3 else 8,tag if i>=2 else p["costCentre"],ot,8 if vac else 0,8 if sick else 0)
            d+=timedelta(days=1)


def period_end(a):
    return a.replace(day=15 if a.day==1 else monthrange(a.year,a.month)[1])


def stage(c,people,start,n):
    require(c.info["practice"],"This action is available only inside a fictional company.")
    end=period_end(start)
    a,b=start.isoformat(),end.isoformat()
    prefix=people[0][2]["code"].split("-")[0]
    key=prefix+"-"+start.strftime("%y%m")+("-P1" if start.day==1 else "-P2")
    events=c.events()
    _,times,cancelled=staff.state(events,b)
    team={p[0] for p in people}
    work=[t for t in times.values() if t["staff"] in team and a<=t["day"]<=b]
    require(not any(t["status"]=="Pending" for t in work),"Review the waiting timesheet before preparing the next payday.")
    require(start.isoformat()>c.info["locked"],"This period is closed. Start a fresh practice copy.")
    require(not any(e["kind"]=="Pay detail" and e["parent"] in team and e["id"] not in cancelled
          and e["data"]["start"]<=b and e["data"]["end"]>=a for e in events),"A custom payroll already covers these dates. Review Pay stubs or start a fresh practice copy.")
    roster(c,people,start,end,key,6 if n==1 else 7,{(t["staff"],t["day"]) for t in work})
    setup_elections(c,people,a)
    events=c.events()
    staff_rows=[pay_row(c,i,emp,rev,p,b,events) for i,(emp,rev,p) in enumerate(people)]
    data=dict(ref=key,day=b,start=a,end=b,bank="1000",staff=staff_rows,cycle=n)
    # Reject a bad fixture in the same transaction, before a learner can see it.
    staff.prepare_run(c,data)
    return c.event("Practice payday",a,data,ref=key)


def current(c,events):
    if not c.info["practice"]:return None
    items=sorted((e for e in events if e["kind"]=="Practice payday"),key=lambda x:x["id"])
    if not items:return None
    people,times,cancelled=staff.state(events)
    active=[e for e in events if e["kind"]=="Pay detail" and e["id"] not in cancelled]
    for item in items:
        data=dict(item["data"])
        a,b=data["start"],data["end"]
        rows=[]
        remainders=[]
        for row in data["staff"]:
            ident=row["id"]
            person=people[ident]
            periods=[x["data"] for x in active if x["parent"]==ident and x["data"]["start"]<=b and x["data"]["end"]>=a]
            if not periods:
                rows.append(dict(row,version=person["revision"]))
                continue
            gaps=[]
            cursor=date.fromisoformat(a)
            while cursor.isoformat()<=b:
                day=cursor.isoformat()
                if not any(p["start"]<=day<=p["end"] for p in periods):
                    if not gaps or gaps[-1][1]!=(cursor-timedelta(days=1)).isoformat():gaps.append([day,day])
                    gaps[-1][1]=day
                cursor+=timedelta(days=1)
            for first,last in gaps:
                waiting=[t for t in times.values() if t["staff"]==ident and first<=t["day"]<=last and t["status"] in ("Approved","Pending")]
                if not waiting and person["basis"]=="Hourly":continue
                remainders.append(dict(id=ident,code=person["code"],start=first,end=last,shifts=len(waiting),
                    hours=sum(t[k] for t in waiting for k in staff.WORK),salary=person["basis"]!="Hourly"))
        if rows or remainders:break
    paid={r["id"] for r in data["staff"]}-{x["id"] for x in rows+remainders}
    data.update(unpaid=remainders,cycleStart=a,cycleEnd=b)
    if not rows and remainders:
        part=remainders[0]
        ident=part["id"]
        data.update(start=part["start"],end=part["end"],remaining=True)
        rows=[dict(id=ident,version=people[ident]["revision"],calc="manual",employee={},employer={},
            vacationCredit="0",sickCredit="0",note="Split training period. Verify remaining deductions manually.")]
    # A reversal can be dated later than the original payday.
    for cancel in (e for e in events if e["kind"]=="Pay cancellation" and e["day"]>data["day"]):
        if any(e["id"]==cancel["data"]["detail"] and e["data"]["start"]<=data["end"] and e["data"]["end"]>=data["start"]
               and e["parent"] in {r["id"] for r in rows} for e in events if e["kind"]=="Pay detail"):
            data["day"]=cancel["day"]
    used={e["ref"] for e in events if e["kind"]=="Payroll"}
    ref=data["ref"]
    n=1
    while ref in used:
        n+=1
        ref=data["ref"]+"-"+str(n)
    result=dict(data,id=item["id"],staff=rows,ref=ref,paid=len(paid),summary=None,details=[])
    if rows:
        try:
            summary,details=staff.prepare_run(c,result)
            result.update(summary=summary,details=[{k:d[k] for k in ("staff","name","regular","overtime","sick","vacation","gross","net","employee","employer","withheld","extra","method")} for d in details])
        except Problem as exc:
            result["problem"]=str(exc)
    else:
        next_day=date.fromisoformat(b)+timedelta(days=1)
        result.update(nextDay=next_day.isoformat(),nextEnd=period_end(next_day).isoformat())
    return result


def advance(c,p):
    c.allow("Owner")
    require(c.info["practice"] and p.get("confirm")=="yes","Confirm the new fictional time records in a practice company.")
    events=c.events()
    info=current(c,events)
    require(info and info["id"]==number(p.get("id")) and not info["staff"],"The practice period changed. Finish the current team first.",409)
    team=staff.directory(events)
    ids=next(e["data"]["staff"] for e in events if e["id"]==info["id"])
    people=[(x["id"],team[x["id"]]["revision"],team[x["id"]]) for x in ids]
    require(all(r["cycle"]=="Twice monthly" and r["status"]=="Active" and not r["end"] for _,_,r in people),
            "The original team has changed. Use a custom run or start a fresh practice copy.")
    return {"event":stage(c,people,date.fromisoformat(info["nextDay"]),info["cycle"]+1)}

