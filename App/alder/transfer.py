"""Rehearse inside a savepoint. A transfer can only create a separate company."""
import csv, io, json, re, sqlite3, secrets
from pathlib import Path
from collections import defaultdict
from .core import Book,Problem,field,day,digest,require,pack,new_book,decimal_text,now,number,chart,rows
from . import sage_files as sf,staff,commerce,banking
from .service import trial

CONTROL={"accounts receivable":"1100","accounts payable":"2000","inventory":"1200",
          "sales tax payable":"2100","payroll tax payable":"2200","credit card payable":"2150",
          "retained earnings":"3100","input tax recoverable":"1300","bank":"1000","cash":"1010"}
KINDS=dict(zip("123456789",["Asset","Liability","Equity","Revenue"]+["Expense"]*5))
DEFAULT={a[0]:a[1:] for a in chart("CA")}


def suggest(data,p):
    overrides=p.get("mapping",{})
    require(isinstance(overrides,dict),"Choose an account mapping.")
    mapped={}
    used=set()
    for code,name,typ,category,currency,gifi in data.get("Accounts",[]):
        require(re.fullmatch(r"\d{4,12}",code) and typ.upper() in "HAGST" and len(typ)==1 and name and len(name)<=90,
                "Check account "+code+". Use a numeric code, name and H, A, G, S or T.")
        if typ.upper() in ("H","S","T"):continue
        require(currency in ("","CAD"),"Only Canadian-dollar accounts are supported.")
        cl=category.casefold()
        kind=category.title() if category.title() in KINDS.values() else KINDS.get(code[0])
        role=CONTROL.get(cl)
        if role in used and role in ("1000","1010","2150"):role=None
        dst=role or (code if code not in DEFAULT or DEFAULT[code][0].casefold()==name.casefold() else "9"+code)
        if code in overrides:dst=overrides[code]
        require(isinstance(dst,str) and re.fullmatch(r"\d{3,12}",dst),"Check the destination code for "+code+".")
        kind=DEFAULT[dst][1] if dst in DEFAULT else kind
        require(kind,"Check the account class for "+code+".")
        mapped[code]=dict(source=code,name=name,kind=kind,code=dst,label=DEFAULT[dst][0] if dst in DEFAULT else name,
            control=DEFAULT[dst][2] if dst in DEFAULT else {"bank":"bank","cash":"bank","credit card payable":"card"}.get(cl,""))
        used.add(dst)
    require(set(overrides)<=set(mapped),"A mapped account is no longer present.")
    return mapped


def drcr(dr,cr):
    debit,credit=sf.amount(dr,True),sf.amount(cr,True)
    require(not (debit and credit),"Choose a debit or a credit on each line.")
    return debit-credit


def reconcile(data,mapping,when,parse_date):
    tb={k:drcr(dr,cr) for k,dr,cr in data.get("Trial balance",[])}
    require(not set(tb)-set(mapping),"Every trial balance number needs a posting account in the Accounts export.")
    require(sum(tb.values())==0,"The trial balance differs by "+decimal_text(sum(tb.values()))+". Correct the source or include missing rows.")
    groups={}
    totals=defaultdict(int)
    for ref,d,kind,memo,code,dr,cr,tag in data.get("Journal history",[]):
        require(code in mapping and parse_date(d)<=when and ref,"Check the journal date, account and reference for "+ref+".")
        j=groups.setdefault(ref,[d,kind,memo,0])
        require(j[:3]==[d,kind,memo],"Use a unique reference for each source journal.")
        value=drcr(dr,cr)
        require(value,"Enter a debit or credit in "+ref+".")
        j[3]+=value
        totals[code]+=value
    for ref,j in groups.items():require(j[3]==0,"Historical journal "+ref+" is out of balance.")
    if totals and tb:
        for code in mapping:
            require(totals[code]==tb.get(code,0),"Journal history differs from trial balance at "+code+". Include opening entries and all movements, or omit history.")
    return tb or dict(totals),len(groups)


def employee_files(c,data,parse_date,when):
    result=[]
    configs={r[0].casefold():r for r in data.get("Pay setup",[])}
    for name,street,unit,city,prov,postal,phone,mobile,_,__,hire,table,freq in data.get("Employees",[]):
        key=name.casefold()
        parts=[x.strip() for x in name.split(",",1)][::-1] if "," in name else name.rsplit(" ",1)
        if key in configs:
            _,code,basis,rate,ot,cycle,hired,region,job,category,method,vac,sick=configs.pop(key)
            require(len(parts)==2 and all(parts),"Use First Last or Last, First for each employee.")
            if hire:require(parse_date(hire)==parse_date(hired),"Check the hire date against Pay setup for "+code+".")
            if freq:require(str(staff.CYCLE.get(cycle))==freq,"Check pay frequency for "+code+".")
            staff.create_or_update(c,dict(code=code,first=parts[0],last=parts[1],street=street,unit=unit,
                city=city,homeRegion=prov,postal=postal,phone=phone,mobile=mobile,homeCountry="CA",job=job,
                hire=parse_date(hired),region=region,status="Active",category=category,basis=basis,
                rate=rate,otRate=ot,cycle=cycle,method=method,openingVacation=vac,openingSick=sick,
                provider="Sage opening schedule",notes="Review deductions and year-to-date earnings before posting pay."))
            result.append([code,name,"Profile created",parse_date(hired),cycle])
        else:
            c.event("Transfer employee",when,dict(name=name,street=street,unit=unit,city=city,homeRegion=prov,postal=postal,
                phone=phone,mobile=mobile,hire=parse_date(hire) if hire else "",taxTable=table,frequency=freq))
            result.append(["",name,"Pay setup needed",hire,freq])
    require(not configs,"Match every Pay setup name to one employee export record.")
    return result


def generate(db,uid,p):
    data,sources=sf.parse(p)
    name=field(p,"name",90)
    require(not db.execute("""SELECT 1 FROM books b JOIN members m ON m.book=b.id
         WHERE m.actor=? AND b.name=? COLLATE NOCASE AND NOT b.archived""",(uid,name)).fetchone(),
         "A business with that name already exists. Choose a distinct name. Existing books stay separate.")
    when=day(p.get("cutoff"))
    parse_date=lambda s:sf.asdate(s,p.get("dateOrder","ymd"))
    key=digest(pack({k:sorted(v) for k,v in data.items()}).encode())
    require(not db.execute("SELECT 1 FROM transfers WHERE owner=? AND fingerprint=? AND undone IS NULL",(uid,key)).fetchone(),
            "These records already have an active transfer. Open that company or undo its unchanged transfer first.")
    mapped=suggest(data,p)
    require(len({r["code"] for r in mapped.values()})==len(mapped),"Two source accounts point to one destination. Give each a separate number.")
    tb,journals=reconcile(data,mapped,when,parse_date)
    config=dict(name=name,country="CA",currency="CAD",region=p.get("region"),framework=p.get("framework","ASPE"),
        fiscal=p.get("fiscal","1"),structure=p.get("structure","Corporation"),classification="Sage 50 transfer",locality=p.get("city",""))
    c=new_book(db,uid,config)
    for r in mapped.values():
        code=r["code"]
        if code not in c.accounts:
            db.execute("INSERT INTO accounts VALUES(?,?,?,?,?)",(c.id,code,r["name"],r["kind"],r["control"]))
    c=Book(db,uid,c.id)
    contacts={}
    for keytype,role in [("Customers","Customer"),("Vendors","Supplier")]:
        for r in data.get(keytype,[]):
            require(r[13] in ("","CAD"),"This transfer supports Canadian-dollar parties only.")
            d=commerce.contact_info(dict(person=r[1],address=", ".join(x for x in r[2:8] if x),phone=r[8],mobile=r[9],
                email=r[11],website=r[12],notes=" · ".join(v for v in [r[14],"Fax "+r[10] if r[10] else ""] if v)))
            require(len(r[0])<=90,"Check the trading name.")
            contacts[role,r[0].casefold()]=c.event(role,when,d,ref=r[0])
    employees=employee_files(c,data,parse_date,when)
    payroll_names={r[0].casefold() for r in data.get("Employees",[])}
    slips=set()
    payroll=[0]*4
    for emp,paydate,ref,*parts in data.get("Payroll history",[]):
        ident=(emp.casefold(),ref.casefold())
        require(ident[0] in payroll_names and ref and ident not in slips and parse_date(paydate)<=when,
                "Check employee, date or duplicate payroll reference in Payroll history.")
        slips.add(ident)
        values=[sf.amount(v,True) for v in parts]
        require(values[0] and values[0]-values[1]==values[3],"Gross less deductions must equal net for "+ref+".")
        payroll=[x+y for x,y in zip(payroll,values)]
    for r in data.get("Project",[]):parse_date(r[1])
    catalog={r[0].upper():r for r in data.get("Inventory",[])}
    require(all(r[2].lower() in ("inventory","service","activity") for r in catalog.values()),"Check the Inventory, Service or Activity item type.")
    expected={m["code"]:tb.get(k,0) for k,m in mapped.items()}
    lines=[(k,v) for k,v in expected.items() if v]
    opening=c.post(when,"Sage 50 · verified balances at transfer","Transfer opening",lines) if lines else None
    totals=dict(Invoice=0,Bill=0,Stock=0)
    for typ,party,ref,issued,due,outstanding in data.get("Open items",[]):
        require(typ in ("Invoice","Bill") and 0<len(ref)<=45,"Use Invoice or Bill and a short original reference.")
        sale=typ=="Invoice"
        person=contacts.get(("Customer" if sale else "Supplier",party.casefold()))
        require(person,"Match the open item to an exported party for "+ref+".")
        value=sf.amount(outstanding)
        dt,due=parse_date(issued),parse_date(due)
        require(dt<=when and dt<=due,"Check the issue and due dates of "+ref+".")
        contact=c.get(person,"Customer" if sale else "Supplier")
        totals[typ]+=value
        tax=dict(treatment="Opening balance",evidence="Imported at cutoff",parts=[],tax=0,recover=0,use=0)
        info=dict(items=[],order=None,address=contact["data"]["address"],contact=person,name=contact["ref"],due=due,
            code="1100" if sale else "2000",memo="Opening balance · issued "+dt,currency="CAD",rate="1",quote="Identity",
            net=value,gross=value,carrying=value,treatment=tax,taxValue=0,recovery=0,tag="",opening=True,issued=dt)
        if not sale:info["supplierRef"]=ref
        c.event(typ,when,info,ref=ref if sale else "bill/"+str(person)+"/"+digest(ref.casefold().encode()),journal=opening,parent=person)
    for item,units,value in data.get("Stock balances",[]):
        sku=item.upper()
        require(sku in catalog and len(sku)<=30 and catalog[sku][2].lower()=="inventory","Match each stock balance to an inventory item.")
        cost=sf.amount(value)
        totals["Stock"]+=cost
        c.event("Stock",when,dict(sku=sku,name=catalog[sku][1] or sku,units=number(units,1000000),value=cost,tag="Opening"),ref="OPEN-"+sku,journal=opening)
    checks=[]
    for k,code,sign in [("Invoice","1100",1),("Bill","2000",-1),("Stock","1200",1)]:
        value=expected.get(code,0)*sign
        require(value==totals[k],f"{k} schedule {decimal_text(totals[k])} differs from {code} at {decimal_text(value)}. Check mapping and opening items.")
        if value:checks.append([k+" detail",value,totals[k]])
    if "Bank statement" in data:
        buf=io.StringIO()
        writer=csv.writer(buf)
        writer.writerow(sf.SUPPLEMENTS["Bank statement"].split(","))
        for date,desc,value,ref in data["Bank statement"]:
            require(parse_date(date)<=when,"Statement dates must not exceed the cutoff.")
            writer.writerow([parse_date(date),desc,decimal_text(sf.amount(value,signed=True)),ref])
        banking.banking(c,dict(action="import",bank="1000",csv=buf.getvalue()))
    actual=trial(c)
    for source,m in mapped.items():
        target=m["code"]
        require(expected[target]==actual[target],"An opening balance failed verification at "+source+".")
        if tb:checks.append([source+" → "+target+" · "+m["name"],expected[target],actual[target]])
    require(sum(actual.values())==0,"Trial balance failed after conversion.")
    notes=["Source files stay unchanged. Only the new company receives records.",
           "Attachments, original audit links, tax rules and prior reconciliations do not transfer."]
    if not tb:notes.append("Records only. No opening balances were supplied.")
    if employees:
        notes.append("Review employee tax elections and statutory year-to-date bases separately. SIN and date-of-birth fields are discarded.")
    pending=sum(not row[0] for row in employees)
    if pending:notes.append(f"{pending} employee records await Pay setup. They cannot be paid yet.")
    if journals or slips:notes.append("History stays searchable in the transfer record. It is never posted twice or used to calculate payroll.")
    if data.get("Bank statement"):notes.append("Bank rows are in chequing 1000 for matching. Supply only outstanding items or an opening statement.")
    if mapped:notes.append("Review account suggestions. Headings and totals stay in the source record. New accounts use the indicated class.")
    if set(expected)&{"1500","1590","2300"}:notes.append("Asset and loan balances do not create schedules or contracts.")
    if journals and not data.get("Trial balance"):notes.append("Balances come from history. No independent trial balance was supplied.")
    details=dict(name=name,cutoff=when,sources=sources,notes=notes,checks=checks,mapping=list(mapped.values()),
        counts={k:len(v) for k,v in data.items()},employees=employees,posted=len(lines),journalCount=journals,payroll=payroll,
        pending=pending,debit=sum(max(0,v) for v in actual.values()),credit=-sum(min(0,v) for v in actual.values()))
    token=digest(pack([uid,config,key,details]).encode())
    return c,key,token,details,data


def request(db,uid,p):
    action=p["action"]
    if action=="transferExample":
        return dict(files=sf.examples(),templates=sf.SUPPLEMENTS)
    if action=="transferMap":
        data,sources=sf.parse(p)
        return dict(mapping=list(suggest(data,p).values()),sources=sources)
    if action=="sageReader":
        from .sage_reader import collect
        return collect()
    if action in ("transferReport","transferUndo"):
        c=Book(db,uid,p.get("book"))
        c.allow("Owner")
        stored=db.execute("SELECT summary FROM transfers WHERE book=? AND owner=? AND undone IS NULL",(c.id,uid)).fetchone()
        require(stored,"No active transfer for this owner.")
        record=json.loads(stored[0])
        last=db.execute("SELECT max(id) FROM audit WHERE book=?",(c.id,)).fetchone()[0]
        changed=record["last"]!=last or db.execute("SELECT count(*) FROM members WHERE book=?",(c.id,)).fetchone()[0]!=1
        if action=="transferReport":return dict(record,canUndo=not changed)
        require(not changed and p.get("confirm")=="UNDO","Only unchanged transferred books can be archived here. Type UNDO to confirm.")
        c.audit("Transfer undone","Archived isolated transfer")
        db.execute("UPDATE transfers SET undone=? WHERE book=?",(now(),c.id))
        db.execute("UPDATE books SET archived=1 WHERE id=?",(c.id,))
        return {"archived":True}
    db.execute("SAVEPOINT transfer_preview")
    try:
        c,key,token,details,data=generate(db,uid,p)
    except sqlite3.IntegrityError as err:
        raise Problem("Repeated reference or inconsistent record. Check the source files.") from err
    finally:
        db.execute("ROLLBACK TO transfer_preview")
        db.execute("RELEASE transfer_preview")
    if action=="transferCheck":return dict(details,token=token)
    require(action=="transferApply" and p.get("verified")=="yes" and p.get("token")==token,
            "Review this exact set of files and mappings before transferring.")
    from run import copy_checked
    original=Path(db.execute("PRAGMA database_list").fetchone()[2])
    backup=original.with_name("Before-Sage-"+secrets.token_hex(6)+".sqlite3")
    copy_checked(original,backup)
    c,key,again,details,data=generate(db,uid,p)
    require(token==again,"The source or mappings changed. Review again.")
    c.audit("Sage 50 transfer",key[:16])
    record=dict(detail=details,archive=data,backup=backup.name,fingerprint=key,
                last=db.execute("SELECT max(id) FROM audit WHERE book=?",(c.id,)).fetchone()[0])
    db.execute("INSERT INTO transfers VALUES(?,?,?,?,?,NULL)",(key,c.id,uid,now(),pack(record)))
    return dict(book=c.id,backup=backup.name)
