"""Trading and operational history for private practice copies, posted through normal subledgers."""
from datetime import date,timedelta
from base64 import b64encode
from . import commerce, plans, cheques, unfinished
from .core import decimal_text
from .operations import operate
from .trade import trade, issue, settle
from .workflow import workflow


def contacts(c,d):
    prefix=d["prefix"]
    city=d["city"]
    seq=d["seq"]
    names=d["parties"]+[
        city+" Community Hall","Silver Birch Offices","Northbank Partners","Pine Loop Lodging",
        city+" Market Collective","Beacon Lane School","Granary Hill Co-op",
        city+" Light & Water","Blue Spruce Communications","West Arch Insurance","Marsh Office Supply",
        "Three Rivers Couriers","Clover & Lane Accounting"]
    reps=["Riley Scott","Alex Rivera","Ari Gupta","Francis Ford","Lily Muir","Charlie Wong",
          "Emery Wood","Noel Hill","Remy Sandhu","Penny Wells","Cam Bell","Sloane Malik",
          "Sky Chen","Harper Flynn","Kit Lawson","Jin Hunt","Lake Morris","Dani Baek"]
    ids=[]
    for i,n in enumerate(names):
        sale=i<3 or 5<=i<12
        street=["Aster Street","Larkspur Crescent","Hollow Pine Road","Finch Terrace"][i%4]
        term="Net 15" if sale else "Net 30"
        site=prefix.lower()+str(i+1)+".example"
        ids.append(trade(c,dict(action="contact",kind="Customer" if sale else "Supplier",name=n,
             address=f'{85+seq+i*13} {street}, {city}, {d["region"]}',terms=term,person=reps[(i+seq)%len(reps)],
             reference=prefix+("-C" if sale else "-V")+str(501+i),email=("billing" if sale else "orders")+"@"+site,
             phone=f'{d["area"]}-555-01{(i+seq*4+40)%100:02}',mobile=f'{d["area"]}-555-01{(i+seq*4+62)%100:02}',
             website="https://"+site,taxNote="Fictional accounts • see the tax treatment on each document",
             notes=("Send invoices to accounts payable. Quote the job number on receipts." if sale else
                    "Match the supplier reference and packing slip before payment. Review statements monthly.")))["event"])
    return ids


def sample_pdf(company,title,subtitle,pairs):
    """Small, dependency-free one-page training attachment. Static text, no actions or links."""
    stream=[]
    def put(x,y,text,size=11,bold=False,colour="0.07 0.20 0.18"):
        s=str(text).replace("\\","\\\\").replace("(","\\(").replace(")","\\)")
        stream.append(f'BT {colour} rg /F{2 if bold else 1} {size} Tf {x} {y} Td ({s}) Tj ET')
    put(44,740,"ALDER    /    FICTIONAL TRAINING DOCUMENT",10,True,"0 0.42 0.34")
    put(44,688,company,23,True)
    put(44,651,title,17,True)
    put(44,624,subtitle,11)
    for i,(name,val) in enumerate(pairs):
        y=562-i*41
        stream.append(f'0.77 0.85 0.81 RG 44 {y+23} m 568 {y+23} l S')
        put(44,y,name,10,True)
        put(206,y,val,10)
    put(44,86,"PRACTICE ONLY    /    Use inside the sample books. No payment or filing is due.",10,True)
    content=("\n".join(stream)+"\n").encode('cp1252','replace')
    objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Count 1 /Kids [3 0 R] >>',
      b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>',
      b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>',
      b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>',
      f'<< /Length {len(content)} >>\nstream\n'.encode()+content+b'endstream']
    raw=bytearray(b'%PDF-1.4\n')
    xref=["0000000000 65535 f "]
    for i,obj in enumerate(objects,1):
        xref.append(f'{len(raw):010} 00000 n ')
        raw+=f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n'
    index=len(raw)
    raw+=('xref\n0 7\n'+'\n'.join(xref)+f'\ntrailer\n<< /Size 7 /Root 1 0 R >>\nstartxref\n{index}\n%%EOF\n').encode()
    return b64encode(raw).decode('ascii')


def employee_files(c,d,people):
    for emp,_,p in people:
        rate=f'{d["currency"]} {float(p["rate"]):,.2f} / '+("year" if p["basis"]=="Salary" else "hour")
        payload=sample_pdf(d["name"],"Original employment terms",p["first"]+" "+p["last"]+"   /   "+p["code"],
            [("Effective",p["hire"]),("Position",p["job"]),("Department",p["department"]),("Reports to",p["manager"]),
             ("Starting rate",rate),("Weekly hours",p["standard"]),("Pay schedule",p["cycle"]),("Payment",p["method"]),
             ("Coverage",p["benefitPlan"]),("Vacation per run",p["vacationCredit"]+" hours")])
        workflow(c,dict(action="personnelFile",id=emp,category="Employment terms",name=p["code"]+"-offer.pdf",bytes=payload))


def evidence(c,d,eid):
    ev=c.get(eid,"Invoice","Bill","Expense")
    v=ev["data"]
    payload=sample_pdf(d["name"],ev["kind"]+"   /   "+ev["ref"],v["name"],[
      ("Document date",ev["day"]),("Source",v["memo"]),("Reference",ev["ref"]),("Currency",v["currency"]),
      ("Before tax",decimal_text(v["net"])),("Tax",decimal_text(v["gross"]-v["net"])),("Total",decimal_text(v["gross"])),
      ("Due date",v["due"]),("Ledger entry","J"+str(ev["journal"])),("Project",v["tag"] or "General")])
    workflow(c,dict(action="upload" if ev["kind"]=="Invoice" else "purchaseReceipt",id=eid,journal=ev["journal"],
              confirmed="yes",category="Customer copy",name=ev["ref"]+".pdf",bytes=payload))


def opening(c,d,first):
    key=d["prefix"]
    rule=trade(c,dict(action="rule",name=key+" training tax 5%",version="DEMO",day=first.isoformat(),region=d["region"],
        verified=min(first,date.today()).isoformat(),source="https://training.example/fictional-rate",
        scope="Fictional arithmetic exercise. Never a rate for filing.",
        components=[dict(type=("State" if d["country"]=="US" else "HST" if d["region"]=="ON" else "GST"),rate="5")]))["event"]
    trade(c,dict(action="approve",id=rule,confirm="APPROVE"))
    loan=operate(c,dict(action="borrow",day=first.isoformat(),name="North Lake • equipment financing",bank="1000",
            amount=str(12000+d["seq"]*320),ref=key+"-FIN"))["event"]
    equipment=operate(c,dict(action="asset",day=first.isoformat(),name="Office computers",bank="1000",
            amount="5400",residual="360",months="36",ref=key+"-A02"))["event"]
    return dict(rule=str(rule),loan=loan,equipment=equipment)


def sale_or_cost(c,d,party,kind,day,ref,memo,amt,code,tax,tag,bank="1000",order=None):
    return issue(c,dict(kind=kind,contact=party,ref=ref,day=day.isoformat(),due=(day+timedelta(days=15 if kind=="Invoice" else 30)).isoformat(),
        memo=memo,tag=tag,items=[dict(code=code,item=memo,qty="1",price=str(amt))],
        currency=d["currency"],bank=bank,tax=tax,recover=kind!="Invoice" and d["country"]=="CA" and tax.isdigit(),
        evidence="Practice only • fictional calculation on the source document",order=order))


def payment(c,doc,when,ref,partial=None):
    gross=c.get(doc,"Invoice","Bill")["data"]["gross"]
    return settle(c,dict(action="settle",id=doc,day=when.isoformat(),amount=decimal_text(gross if partial is None else partial),bank="1000",ref=ref))


def month(c,d,ids,ac,start,m,key):
    at=lambda n:start.replace(day=n)
    s=d["seq"]
    tax=ac["rule"]
    sale_code="4000" if s in (1,5,7,10,11) else "4100"
    for i in range(3):
        idx=5+(m*3+i)%7
        memo=d["work"].split("|")[i]+" • "+at(1).strftime("%B")
        ref="INV-1041" if not m and not i else key+"-W"+str(i)
        eid=sale_or_cost(c,d,ids[idx],"Invoice",at(4+i),ref,memo,491+57*s+43*m+97*i,sale_code,tax,key)
        payment(c,eid,at(10+i),key+"-WIRE"+str(i))
        if not i:evidence(c,d,eid)
    # The monthly operating job uses different quantities and vendors by sector.
    freight=("Emergency vehicle restock","Bakery packaging","Field hydraulics","Seasonal materials","Route fuel",
             "Guest housekeeping","Colour calibration","Counter displays","Workshop materials","Site consumables",
             "Kitchen provisions","Fulfilment packing","Shop tooling","Delivery fuel","Survey flags")[s]
    costs=[1780,2115,2405,1440,3500,2220,732,1780,585,2990,2150,2550,2795,1470,935][s]
    load=d["volumes"][start.month-1]
    sale_or_cost(c,d,ids[3],"Expense",at(14),key+"-FIELD",freight,costs*load//10,"5000",tax,tag=key)
    for k,(idx,memo,amt,code) in enumerate([(12,"Heat and electricity",309+22*m+s,"5900"),
           (13,"Business phone and internet",124+s,"5900"),(14,"General liability cover",218+s*8,"5300"),
           (15,"Printer and office stock",63+11*m+s,"5100"),(16,"Local deliveries",111+13*m+s,"5400"),
           (17,"Bookkeeping services",407+3*s,"5300")]):
        kind="Bill" if k in (0,1,5) else "Expense"
        eid=sale_or_cost(c,d,ids[idx],kind,at(2+k),key+"-AP"+str(k),memo,amt,code,tax if k!=2 else "Outside scope",key)
        if kind=="Bill":payment(c,eid,at(13+k),key+"-ACH"+str(k))
        if k==0:evidence(c,d,eid)
    operate(c,dict(action="repay",day=at(23).isoformat(),id=ac["loan"],amount="320",interest=str(69-2*m+s),
           name="Equipment loan instalment",ref=key+"-LOAN",bank="1000"))
    operate(c,dict(action="depreciate",day=at(25).isoformat(),id=ac["equipment"],name="Office computers",ref=key+"-IT"))
    for i,item in enumerate(d["extra"][:2]):
        sku=d["prefix"]+"-"+["A","B"][i]
        qty=12+m+i*3
        operate(c,dict(action="receive",name=item,sku=sku,units=str(qty),amount=str(qty*(11+i*7+int(m/3))),
            bank="1000",ref=key+"-IN"+str(i),day=at(5+i).isoformat()))
        operate(c,dict(action="consume",name=item,sku=sku,units=str(qty-2-i),tag=key,
            ref=key+"-OUT"+str(i),day=at(19+i).isoformat()))
    for code,v in [(sale_code,30*d["price"]),("5500",21200),("5200",d["rent"]),("5900",550),("5100",250)]:
        operate(c,dict(action="budget",code=code,amount=str(v),name="Operating plan",ref=key+"-B"+code,day=start.isoformat()))


def current(c,d,ids,ac,start,source):
    at=lambda n:start.replace(day=n)
    prefix=d["prefix"]
    tag=d["extra"][2]
    tax=ac["rule"]
    work=d["work"].split("|")
    code="4000" if d["seq"] in (1,5,7,10,11) else "4100"
    # Preserve the original month-end exercise. Start a second, open period after its cutoff.
    evidence(c,d,source)


    schedule=[]
    for i,(kind,idx,memo,amt,account) in enumerate([
       ("Quote",6,work[1],1750,code),("Sales order",8,work[2],2400,code),
       ("Purchase order",3,d["stock"],437,"5100"),("Quote",10,work[2],985,code),
       ("Purchase order",15,"Office materials",165,"5100")]):
        schedule.append(commerce.order(c,dict(kind=kind,contact=ids[idx],ref=prefix+"-ORD"+str(201+i),
            day=at(1).isoformat(),expires=(start+timedelta(days=30)).isoformat(),memo=memo,tag=tag,currency=d["currency"],
            items=[dict(item=memo,code=account,qty="1",price=str(amt))])))
    for i in range(6):
        inv=sale_or_cost(c,d,ids[5+i],"Invoice",at(1+i),prefix+"-OPEN"+str(i+1),work[i%3],
               [1860,2750,3420,410,1120,985][i],code,tax,tag,order=schedule[3] if i==5 else None)
        if i==0:payment(c,inv,at(7),prefix+"-PART",72500)
        if i==3:settle(c,dict(action="credit",id=inv,ref=prefix+"-CN1",day=at(8).isoformat(),memo="Order cancelled before delivery"))
        if i==1:evidence(c,d,inv)
    for i,(idx,memo,amt,acct) in enumerate([(3,d["equipment"]+" service",835,"5300"),(12,"Power",330,"5900"),(15,"Office materials",165,"5100"),(13,"Internet",148,"5900"),(17,"Monthly support",356,"5300")]):
        bill=sale_or_cost(c,d,ids[idx],"Bill",at(i+2),prefix+"-DUE"+str(i+1),memo,amt,acct,tax,tag,order=schedule[4] if i==2 else None)
        if i==0:payment(c,bill,at(8),prefix+"-DEPOSIT",25000)
        if i==1:evidence(c,d,bill)
        if i==3:payment(c,bill,at(10),prefix+"-CHEQUE")
        if i==4:settle(c,dict(action="credit",id=bill,ref=prefix+"-CR1",day=at(8).isoformat(),memo="Supplier withdrew estimate"))
    commerce.transfer(c,dict(fromBank="1000",toBank="1010",amount="350",day=at(2).isoformat(),ref=prefix+"-FLOAT",memo="Petty cash float"))
    for k,(acct,cost) in enumerate([("2150",137),("1010",36),("1000",82)]):
        expense=sale_or_cost(c,d,ids[15 if k!=1 else 16],"Expense",at(6+k),prefix+"-POS"+str(k+1),
                  ["Office materials","Local delivery","Printer toner"][k],cost,"5100" if k!=1 else "5400",tax,tag,acct)
        evidence(c,d,expense)
    commerce.transfer(c,dict(fromBank="1000",toBank="2150",amount="75",day=at(11).isoformat(),ref=prefix+"-CARD",memo="Card payment"))
    cheques.dispatch(c,dict(action="chequeLayout",bank="1000",layout="Top",dateStyle="YYYYMMDD",template="Practice stock • non-negotiable"))
    cheques.dispatch(c,dict(action="issueCheques",ids=[expense],verified="yes",bank="1000",serial=8101+d["seq"]*10))
    # Two paid supplier items illustrate an ordinary print and a spoiled sheet.
    ready=[e for e in c.events("Payment") if e["ref"] in (prefix+"-DEPOSIT",prefix+"-CHEQUE")]
    print_jobs=cheques.dispatch(c,dict(action="issueCheques",bank="1000",serial=811+d["seq"]*10,
                            ids=[e["id"] for e in ready],verified="yes"))["ids"]
    for status in ("Print requested","Printed"):
        cheques.dispatch(c,dict(action="chequeState",ids=print_jobs,status=status,verified="yes"))
    cheques.dispatch(c,dict(action="chequeState",ids=print_jobs[1:],status="Void",reason="Practice stock spoiled during alignment",verified="yes"))
    for i,(kind,idx,memo,val,acct) in enumerate([("Bill",4,"Office lease",d["rent"],"5200"),
                       ("Invoice",11,work[2]+" • ongoing contract",2150,code)]):
        due=at(1)+timedelta(days=30 if kind=="Bill" else 15)
        plans.dispatch(c,dict(action="savePlan",frequency="Monthly",name=memo,payload=dict(action="issue",kind=kind,
             contact=ids[idx],ref=prefix+"-MONTH"+str(i),currency=d["currency"],memo=memo,amount=str(val),code=acct,
             bank="1000",tax="Outside scope",tag=tag,evidence="Training plan • terms per sample contract",
             day=at(1).isoformat(),due=due.isoformat())))
    for i,(kind,idx,acct,label,amt) in enumerate([("Invoice",6,code,work[1],730),("Bill",16,"5400","Rush delivery",42)]):
        unfinished.save(c,dict(kind=kind,fields=dict(ref=prefix+"-DRAFT"+str(i+1),contact=str(ids[idx]),day=at(3).isoformat(),
            due=(at(3)+timedelta(days=15 if i==0 else 30)).isoformat(),memo=label,code=acct,tag=tag,amount=str(amt),
            evidence="Practice work order",tax="Outside scope",currency=d["currency"]),items=[]))
    for code_,v in [(code,30*d["price"]),("5500",21200),("5200",d["rent"]),("5900",550),("5100",250)]:
        operate(c,dict(action="budget",code=code_,amount=str(v),name="Operating plan",ref=prefix+"-NEW"+code_,day=start.isoformat()))
    for i,task in enumerate(["Review and post team payroll","Check unpaid supplier bills","Confirm the opening order","Count stock","Verify the next time sheet"]):
        c.event("Task",at(15+i).isoformat(),dict(name=task,owner=d["team"][i][0]))

