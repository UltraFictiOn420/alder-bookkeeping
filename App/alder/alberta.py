"""Local, entirely fictional Alberta books. Five completed statement cycles and one repair exercise."""
from datetime import date,timedelta
from .core import new_book,decimal_text,rows
from .service import ledger,trial
from .trade import issue,settle,trade,open_item
from .operations import operate
from .staff import create_or_update,post_run
from .banking import banking

# Company, community, work, equipment, consumable, monthly volumes, contacts and team.
FIRMS={
"Heating & plumbing":(
 "Copper Finch Mechanical","Edmonton","Furnace tune-ups|Tenant plumbing repairs|Boiler installations","Pipe threading machine","Valve kit",
 [11,9,7,6,6,8,8,9,11,13,14,13],
 ["Ridgewalk Housing Co-op","Kestrel Property Care","Elder Street Rentals","Riverbend Service Parts","Whistle Yard Leasing"],
 "After the first cold snap, the dispatch board fills up. A property manager pays several suites together. Check the work orders before applying the transfer.",
 [("Nadia Belcourt","Service manager",86400,"Moved from the tools into dispatch. Reviews emergency call-outs on Monday mornings."),
 ("Rahul Gill","Estimator",69000,"Prepares boiler quotes and follows up on approved work orders."),
 ("Dylan Parry","Journeyperson plumber",39,"Takes the weekend rotation and logs job numbers from the van."),
 ("Grace Liu","Parts clerk",24,"Works Saturdays around her supply chain classes. Checks bins against van stock."),
 ("Theo Cardinal","Apprentice",25,"New to the install crew. Pairs with Dylan on safety checks.")]),
"Bakery & cafés":(
 "Oat & Ember Bakehouse","Calgary","Wholesale bread trays|Breakfast catering|Market counter sales","Deck oven","Bread flour sack",
 [7,8,8,9,10,11,12,12,10,10,10,14],
 ["Briarstone Hotel","Two Pines Events","Chinook Lunch Club","Wheatfield Mill Supply","Sunrise Arcade Properties"],
 "Wholesale bread goes out before the doors open. Weekend counter deposits arrive in batches. The catering customer pays by transfer after each event.",
 [("Simone Lau","Head baker",68200,"Starts at 4 am and sets the production sheet for the next shift."),
 ("Idris Okafor","Catering lead",58800,"Keeps wholesale orders separate from counter sales."),
 ("Rosa Alvarez","Pastry baker",26,"Runs early production and covers larger weekend orders."),
 ("Ellis Park","Market assistant",19,"Covers the Saturday stall and reconciles the card terminal each night."),
 ("Mina Haddad","Counter attendant",20,"New evening closer. Shadows Ellis on the market run.")]),
"Farm equipment repair":(
 "Coulee Bench Ag Repair","Lethbridge","Field service calls|Hydraulic rebuilds|Harvest inspections","Mobile service trailer","Hydraulic seal set",
 [6,7,9,12,13,11,10,14,15,11,7,6],
 ["Aspen Gate Farms","Prairie Lantern Produce","Blue Silo Growers","South Flats Hydraulics","West Coulee Industrial"],
 "Planting and harvest change the workload. Separate parts from labour on field calls and track which farms still owe for harvest inspections.",
 [("Leah Hofer","Shop foreperson",82400,"Books winter rebuilds when field work slows down."),
 ("Evan Sinclair","Service adviser",63200,"Checks work orders with growers before billing travel time."),
 ("Marta Kowal","Heavy equipment technician",41,"Splits time between the shop and the mobile repair trailer."),
 ("Finn Lam","Inventory assistant",23,"Counts fittings and seals on Saturdays while studying at college."),
 ("Jules Pelletier","Field apprentice",28,"Recently joined the road crew and rides with Marta.")]),
"Landscape & snow":(
 "Juniper Bend Grounds","Red Deer","Commercial site care|Seasonal cleanup|Equipment call-outs","Compact loader","Fleet service kit",
 [12,10,9,10,13,14,13,12,10,9,12,13],
 ["Willowgate Condos","Parkland Terrace Shops","Fox Run Offices","Aspen Mile Equipment","Creek Park Yards"],
 "The crew changes from mowing to snow routes. Follow site costs, compare busy and quiet months and separate the equipment payment from fuel and materials.",
 [("Kris Sandhu","Route supervisor",73500,"Plans two routes and checks after-hours site logs before payroll."),
 ("Mei Tan","Contracts coordinator",60200,"Manages renewals and tracks the first snowfall call-outs."),
 ("Rowan Fraser","Equipment operator",33,"Moves between summer grounds work and winter clearing."),
 ("Amira Noor","Weekend crew member",22,"Covers weekend paths and logs equipment hours after each shift."),
 ("Owen Hartley","Grounds assistant",23,"New crew member learning the shopping centre route.")]),
"Freight & logistics":(
 "Boreal Spur Freight","Grande Prairie","Scheduled freight runs|Site deliveries|Return loads","Liftgate and pallet system","Tie-down set",
 [10,11,9,7,8,10,11,12,12,13,12,10],
 ["Bear Track Services","North Fork Supply","Driftwood Fixtures","Blue Lake Fleet Supply","Spruce Loop Terminals"],
 "A return load covers part of each trip. Check the proof of delivery, card fees and yard lease separately from the customer payment.",
 [("Avery Ross","Fleet supervisor",88700,"Reviews maintenance bookings and covers early dispatch."),
 ("Anika Shah","Dispatcher",67000,"Checks signed delivery slips against the daily load sheet."),
 ("Cam Desjarlais","Delivery driver",36,"Takes local runs and trains drivers on tailgate inspections."),
 ("Nico Santos","Dock assistant",25,"Loads the Saturday run and helps count returned pallets."),
 ("Joanne Ellis","Driver trainee",29,"Rides along with Cam and records equipment checks.")]),
"Mountain hospitality":(
 "Pika Ridge Guesthouse","Canmore","Group room nights|Retreat bookings|Breakfast packages","Commercial laundry system","Guest linen bundle",
 [10,11,10,7,9,13,15,15,12,8,7,13],
 ["Summit Loop Tours","Glacier Trail Retreats","Alpine Arts Weekend","Three Peaks Linens","Larch Court Holdings"],
 "Weekends and group tours fill the rooms in summer. Tour operators pay later than individual guests. Trace group bookings through the bank deposits.",
 [("Claire Morin","Guesthouse manager",77800,"Schedules weekend coverage and reviews group bookings."),
 ("Sam Dube","Reservations lead",63000,"Tracks group deposits and follows up with tour organizers."),
 ("Ivy Chen","Housekeeping lead",29,"Trains room attendants and keeps the laundry schedule."),
 ("Mateo Cruz","Breakfast host",21,"Works Saturday breakfasts around a guiding course."),
 ("Priya Desai","Guest services assistant",22,"New to the front desk. Learns the group arrival routine from Sam.")])
}


def catalog():
    return {k:dict(name=x[0],city=x[1],work=x[2],brief=x[7],lead=x[8][0][0],team=len(x[8])) for k,x in FIRMS.items()}


def begin(db,uid,scenario,today):
    name,city,work,equipment,stock,volumes,parties,brief,team=FIRMS[scenario]
    services=work.split("|")
    c=new_book(db,uid,dict(name=name,country="CA",region="AB",currency="CAD",framework="ASPE",structure="Corporation",
        fiscal="1",classification=scenario,locality=city,timezone="America/Edmonton",payroll="Fictional training register"),True)
    seq=list(FIRMS).index(scenario)
    prefix=["CF","OE","CB","JB","BS","PR"][seq]
    last=today.replace(day=1)-timedelta(days=1)
    months=[]
    x=last
    for _ in range(6):
        months.insert(0,(x.replace(day=1),x))
        x=x.replace(day=1)-timedelta(days=1)
    first=months[0][0]
    bank="1000"
    c.post(first.isoformat(),"Opening funds for "+city+" operations","Opening",[(bank,6400000+seq*250000),("3000",-6400000-seq*250000)])
    contacts=[trade(c,dict(action="contact",kind="Customer" if i<3 else "Supplier",name=n,
            address=city+", Alberta",terms="Net 15" if i<3 else "Net 30",
            email="accounts"+str(i)+"@"+prefix.lower()+".example",phone="403-555-01%02d"%(seq*10+i)))["event"] for i,n in enumerate(parties)]
    people=[]
    for i,(person,role,rate,story) in enumerate(team):
        f,l=person.split()
        hire=first-timedelta(days=[2010,980,480,137,0][i]) if i!=4 else months[4][0]
        salary=i<2
        p=dict(code=prefix+"-%03d"%(101+i),first=f,last=l,preferred=f,job=role,city=city,region="AB",homeRegion="AB",homeCountry="CA",
            hire=hire.isoformat(),status="Active",category="Part-time" if i==3 else "Full-time",
            method="Direct deposit",basis="Salary" if salary else "Hourly",cycle="Twice monthly",rate=str(rate),
            otRate="0" if salary else str(rate*1.5),standard="6" if i==3 else "40",openingVacation="0" if i==4 else str([52,36,24,6][i]),
            openingSick="0" if i==4 else "12",vacationCredit="0.5" if i==3 else "3",sickCredit="0.25" if i==3 else "1",
            phone=("780" if city in ("Edmonton","Grande Prairie") else "403")+"-555-01%02d"%(seq*10+i+5),
            email=f.lower()+"@"+prefix.lower()+".example",notes=story,manager=team[0][0] if i else "Owner",
            department="Office" if salary else "Operations",location=city,costCentre=prefix+("-ADM" if salary else "-OPS"),
            provider="Practice pay register",classification="Training file",reviewDate=(hire+timedelta(days=365*(1+(last-hire).days//365))).isoformat())
        eid=create_or_update(c,p)
        people.append([eid,eid,p])
        c.event("Employee memo",max(hire,first).isoformat(),dict(topic="Team introduction",note=story),parent=eid)
    price=[1130,930,1280,1040,1260,1100][seq]
    amount=[12000,15600,27600,28800,13200,14400][seq]
    equip=operate(c,dict(action="asset",name=equipment,ref=prefix+"-A01",bank=bank,amount=str(amount),months="48",day=first.isoformat()))["event"]
    base=dict(tax="Outside scope",evidence="Training register. Tax excluded for the month-end exercise.")
    def collect(doc,d,value,ref):
        return settle(c,dict(action="settle",id=doc,day=d.isoformat(),amount=str(value),bank=bank,ref=ref))
    def charge(kind,d,idx,ref,memo,value,code,tag="",units=1):
        return issue(c,dict(base,kind=kind,ref=ref,contact=contacts[idx],amount=str(value),day=d.isoformat(),
              items=[dict(item=memo,code=code,qty=str(units),price=str(value//units))],
              due=(d+timedelta(days=15 if idx<3 else 30)).isoformat(),code=code,memo=memo,bank=bank,tag=tag))
    def shift(eid,d,h,project,ot=0,vac=0,approve=True):
        # Seed historical records without repeatedly scanning the entire fixture for each workday.
        t=c.event("Time record",d.isoformat(),dict(regular=h*100,overtime=ot*100,vacation=vac*100,sick=0,tag=project,note="Shift log"),parent=eid)
        if approve:
            c.event("Time decision",d.isoformat(),dict(decision="Approved",note="Checked against the shift log"),str(t),parent=t)
        return t
    previous=None
    for m,(start,end) in enumerate(months):
        key=prefix+"-"+start.strftime("%y%m")
        at=lambda n:start.replace(day=n)
        volume=volumes[start.month-1]
        jobs=[(volume+i+seq%2)*price for i in range(3)]
        for i,amount in enumerate(jobs):
            d=at([2,7,12][i])
            inv=charge("Invoice",d,i,key+"-S"+str(i+1),services[i]+" / "+d.strftime("%B"),amount,"4100" if seq not in (1,5) else "4000",key,volume+i+seq%2)
            if i==2 and m==5:
                late=inv
                unpaid=amount
                continue
            partial=amount//2 if i==1 else amount
            collect(inv,d+timedelta(days=4),partial,key+"-D"+str(i))
            if amount>partial:
                collect(inv,d+timedelta(days=14),amount-partial,key+"-B"+str(i))
        charge("Expense",at(1),4,key+"-RENT","Monthly lease / "+city,[3400,3800,3200,2800,4350,6200][seq],"5200")
        supplies=1350+volume*88+seq*37
        bill=charge("Bill",at(9),3,key+"-PARTS",equipment+" maintenance and supplies",supplies,"5300",key)
        if previous: collect(previous[0],at(3),previous[1],key+"-EFT")
        previous=bill,supplies
        operate(c,dict(action="receive",name=stock,ref=key+"-STOCK",day=at(4).isoformat(),bank=bank,sku=prefix+"-KIT",
                       units=str(volume+4),amount=str((volume+4)*(27+seq*6))))
        operate(c,dict(action="consume",name=stock,ref=key+"-USED",day=at(21).isoformat(),sku=prefix+"-KIT",units=str(volume+3),tag=key))
        operate(c,dict(action="depreciate",name=equipment,ref=key+"-DEP",day=end.isoformat(),id=equip))
        if m==3:
            emp,rev,p=people[2]
            full=dict(p,id=emp,version=rev,effectiveFrom=start.isoformat(),change="Trade skills review",rate=str(team[2][2]+2),otRate=str((team[2][2]+2)*1.5))
            people[2][1]=create_or_update(c,full)
        for half,(a,b) in enumerate(((start,at(15)),(at(16),end))):
            batch=[]
            for i,(emp,rev,p) in enumerate(people):
                if p["hire"]>a.isoformat(): continue
                if i>=2:
                    d=a
                    while d<=b:
                        if (i==3 and d.weekday()==5) or (i!=3 and d.weekday()<5):
                            vac=i==2 and m==2 and d==next(at(q) for q in range(9,13) if at(q).weekday()<5)
                            shift(emp,d,0 if vac else 6 if i==3 else 8,key,1 if i==2 and d.weekday()==4 and not vac else 0,8 if vac else 0)
                        d+=timedelta(days=1)
                # Fictional amounts from a teaching register, never a tax rate or statutory example.
                withheld=[916,675,478,18,315][i]
                batch.append(dict(id=emp,version=rev,employee={"Federal":str(withheld),"Benefits":"8"},
                    employer={"Other":str([180,144,118,9,80][i])},note="Manual training register",tag=p["costCentre"]))
            result=post_run(c,dict(staff=batch,verified="yes",ref=key+"-P"+str(half+1),bank=bank,
                start=a.isoformat(),end=b.isoformat(),day=b.isoformat()))
        due=-trial(c)["2200"]
        if m<5:
            operate(c,dict(action="remit",name="Training payroll clearing",day=end.isoformat(),amount=decimal_text(due),ref=key+"-REM",bank=bank))
        else:
            amount=86+seq*13
            source=charge("Expense",at(17),3,key+"-SHOP",stock+" / counter receipt",amount,"5100")
            source_j=c.get(source,"Expense")["journal"]
        lines=[l for l in ledger(c) if l["code"]==bank and start.isoformat()<=l["day"]<=end.isoformat()]
        pairs=[]
        for n,l in enumerate(lines):
            r=key+"-"+str(n+1).zfill(3)
            row=c.event("Bank row",l["day"],dict(bank=bank,memo=l["memo"][:155],amount=l["amount"],reference=bank+"/"+r),bank+"/"+r)
            pairs.append(dict(row=row,line=l["id"]))
        if m<5:
            banking(c,dict(action="reconcile",bank=bank,day=end.isoformat(),ending=decimal_text(trial(c)[bank]),pairs=pairs))
    # A second copy of a supplier receipt was keyed as a journal. Only its original hit the bank.
    duplicate=c.post(at(18).isoformat(),"Receipt copy / "+key+"-SHOP","Journal",[("5100",amount*100),(bank,-amount*100)])
    fee=14+seq
    banking(c,dict(action="import",bank=bank,csv="date,description,amount,reference\n"+
           end.isoformat()+","+parties[2]+" transfer,"+str(unpaid)+",LATE-"+prefix+"\n"+
           end.isoformat()+",Monthly bank service fee,-"+str(fee)+",FEE-"+prefix))
    target=trial(c)[bank]+(amount+unpaid-fee)*100
    if today.day>=2:
        d=today-timedelta(days=1)
        shift(people[2][0],d,8,"Service",1,approve=False)
        shift(people[4][0],d,7,"Training")
    for title in ("Check "+parties[2]+" transfer","Compare "+key+"-SHOP with the bank feed","Investigate service charge"):
        c.event("Task",end.isoformat(),dict(name=title,owner="Practice team"))
    c.event("Month exercise",end.isoformat(),dict(brief=brief,city=city,sector=scenario,source=source_j,
        duplicate=duplicate,duplicateAmount=amount*100,invoice=late,invoiceRef=c.get(late,"Invoice")["ref"],
        payer=parties[2],receipt=unpaid*100,fee=fee*100,start=start.isoformat(),end=end.isoformat(),through=first.isoformat(),
        target=target,bill=bill,ap=supplies*100,tag=key,lead=team[0][0],shifts=len(c.events("Time record"))))
    return {"book":c.id}


def progress(c,events):
    if not c.info["practice"]: return None
    item=next((x for x in events if x["kind"]=="Month exercise"),None)
    if not item: return None
    d=item["data"]
    end=d["end"]
    balances=trial(c,end)
    lines=ledger(c,end)
    matches={r["line"]:r["bankrow"] for r in rows(c.db,"SELECT line,bankrow FROM matches WHERE book=?",c.id)}
    byid={x["id"]:x for x in events}
    late=[x for x in events if x["kind"]=="Payment" and x["parent"]==d["invoice"] and x["day"]<=end]
    paid=open_item(byid[d["invoice"]],late)[0]==0
    def reconciled(l,ref):
        return l["id"] in matches and byid[matches[l["id"]]]["ref"]=="1000/"+ref+"-"+d["tag"].split("-")[0]
    fee=[l["journal"] for l in lines if l["amount"]==d["fee"] and l["code"]=="5800" and d["start"]<=l["day"]]
    posted=any(l["journal"] in fee and l["code"]=="1000" and l["amount"]==-d["fee"] for l in lines)
    ok=any(x["kind"]=="Reconciliation" and x["day"]==end and x["data"]["bank"]=="1000" and x["data"]["ending"]==d["target"] for x in events)
    matched=any(l["journal"] in fee and reconciled(l,"FEE") for l in lines) and any(l["journal"] in {x["journal"] for x in late} and reconciled(l,"LATE") for l in lines)
    original=not any(l["reversal"]==d["source"] for l in lines)
    checks=[original and any(l["reversal"]==d["duplicate"] for l in lines),paid,posted,ok and matched,
            balances["1000"]==d["target"] and balances["1100"]==0 and -balances["2000"]==d["ap"] and open_item(byid[d["bill"]],[x for x in events if x["day"]<=end])[0]==d["ap"]]
    return dict(d,challenge=challenge(events,d)[0],checks=checks,passed=all(checks),cash=balances["1000"],actualAP=-balances["2000"],actualAR=balances["1100"])
def challenge(events,d):
    sector=d["sector"]
    reference=d["tag"]
    lines=[x for x in events if d["through"]<=x["day"]<=d["end"]]
    if sector=="Heating & plumbing":
        title="Dylan’s raise"
        question="How much did Dylan Parry’s regular hourly rate increase after the trade skills review?"
        hint="Open Dylan’s profile and compare the two hourly rates under Pay & tax. Enter the difference per hour."
        report="Employees"
        emp=next(x for x in events if x["kind"]=="Employee" and x["ref"]=="CF-103")
        result=next(x["data"]["rate"] for x in events if x["kind"]=="Employment change" and x["parent"]==emp["id"])-emp["data"]["rate"]
    elif sector=="Bakery & cafés":
        title="Saturday market stock"
        question="What was the carrying value of flour still in stock at the end of the practice month?"
        hint="In Inventory valuation, find OE-KIT. Use the remaining value in dollars, not the number of sacks."
        report="Inventory valuation"
        result=sum(e["data"]["value"] for e in lines if e["kind"]=="Stock" and e["data"]["sku"]=="OE-KIT")
    elif sector=="Farm equipment repair":
        title="The mobile service trailer"
        question="What amount remains on the books for the service trailer after the six recorded monthly charges?"
        hint="Read the Fixed asset register. Compare the cost and accumulated depreciation against the book value."
        report="Fixed asset register"
        result=sum(e["data"]["cost"] for e in lines if e["kind"]=="Asset")-sum(e["data"]["charge"] for e in lines if e["kind"]=="Depreciation")
    elif sector=="Landscape & snow":
        title="The busiest month"
        question="How much revenue did the strongest of the six months earn?"
        hint="Compare Revenue across the six rows of Monthly results. Use the highest dollar amount."
        report="Monthly results"
        result=max(sum(e["data"]["net"] for e in lines if e["kind"]=="Invoice" and e["day"][:7]==m)
                   for m in {e["day"][:7] for e in lines})
    elif sector=="Freight & logistics":
        title="The new driver’s first pay"
        question="What was Joanne Ellis’s gross pay on her first pay statement?"
        hint="Open Employee earnings and look up BS-105. Use the earliest gross amount before deductions."
        report="Employee earnings"
        result=next(e["data"]["gross"] for e in lines if e["kind"]=="Pay detail" and e["data"]["code"]=="BS-105")
    else:
        title="Ivy’s vacation balance"
        question="How many vacation hours does Ivy Chen have at the end of the practice month?"
        hint="In Leave balances find PR-103. Compare Ivy’s opening hours, vacation used and credits over twelve pay runs."
        report="Leave balances"
        from .staff import state
        result=next(p["vacationBalance"] for p in state(events,d["end"])[0].values() if p["code"]=="PR-103")
    attempts=[e for e in events if e["kind"]=="Field exercise"]
    return dict(title=title,question=question,hint=hint,report=report,tries=len(attempts),
                solved=any(e["data"]["correct"] for e in attempts)),result


def assess(c,p):
    from .core import require,money
    events=c.events()
    x=next((e for e in events if e["kind"]=="Month exercise"),None)
    require(c.info["practice"] and x,"Select a practice business with a field exercise.")
    q,answer=challenge(events,x["data"])
    value=money(p.get("result"),zero=True)
    return {"event":c.event("Field exercise",date.today().isoformat(),dict(correct=value==answer,amount=value),parent=x["id"]),
            "correct":value==answer}
