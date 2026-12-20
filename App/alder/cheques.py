"""Numbered, non-posting cheque register for previously posted disbursements."""
from datetime import date
from collections import defaultdict
from .core import field,require,number,choice,rows,money
from . import staff

ACTIONS={"issueCheques","chequeState","chequeLayout"}
PRIVATE={"Payroll cheque","Payroll cheque action"}
ISSUES={"Cheque","Payroll cheque"}
STATES={"Cheque action","Payroll cheque action"}
FORMATS=["Top","Middle","Bottom"]


def layouts(events):
    result={}
    for x in sorted(events,key=lambda e:e["id"]):
        if x["kind"]=="Cheque layout":
            result[x["data"]["bank"]]=x["data"]
    return result


def source_rows(c,events):
    entries={e["id"]:e for e in events}
    outgoing=defaultdict(list)
    for x in rows(c.db,"""SELECT l.id,l.journal,l.code,l.amount,m.line,r.day AS clearedOn FROM lines l JOIN accounts a
                ON l.book=a.book AND l.code=a.code LEFT JOIN matches m ON m.line=l.id AND m.book=l.book
                LEFT JOIN events r ON r.id=m.closing AND r.book=m.book
                WHERE l.book=? AND a.control='bank' AND l.amount<0""",c.id):
        outgoing[x["journal"]].append(x)
    reversed_j={x["reversal"] for x in rows(c.db,"SELECT reversal FROM journals WHERE book=? AND reversal IS NOT NULL",c.id)}
    result={}
    for e in events:
        j,d,k=e["journal"],e["data"],e["kind"]
        if not j or not outgoing.get(j):
            continue
        link=d.get("bankLine") if k=="Pay detail" else None
        candidates=[x for x in outgoing[j] if link is None or x["id"]==link]
        if len(candidates)!=1:
            continue
        line=candidates[0]
        payslip=None
        if k=="Pay detail":
            if d["method"] not in ("Cheque","Check"):
                continue
            label=d["name"]
            amount=d["net"]
            ref=entries[d["batch"]]["ref"]
            memo="Payroll "+d["start"]+" to "+d["end"]
            payslip={key:d[key] for key in ("start","end","code","gross","withheld","employee","regular","overtime","vacation","sick")}
        elif k=="Payment" and entries.get(e["parent"],{}).get("kind")=="Bill":
            bill=entries[e["parent"]]
            label=bill["data"]["name"]
            ref=e["ref"]
            amount=d["cash"]
            memo="Bill "+bill["ref"]
        elif k=="Expense":
            ref=e["ref"]
            label=d["name"]
            amount=d["carrying"]
            memo=d["memo"]
        else:
            continue
        bank=line["code"]
        if not payslip or link:
            require(amount==-line["amount"],"The cheque expense does not match the posted bank line.")
        result[e["id"]]=dict(source=e["id"],day=e["day"],journal=j,bank=bank,ref=ref,payee=label,
                 amount=amount,memo=memo,kind="Payroll" if payslip else "Bill payment" if k=="Payment" else "Expense",
                 pay=payslip,bankLine=line["id"],clearedOn=line["clearedOn"],cleared=bool(line["line"]),reversed=j in reversed_j)
    return result


def projection(c,events,access):
    sources=source_rows(c,events)
    registry={}
    occupied=set()
    serials=defaultdict(int)
    for e in sorted(events,key=lambda e:e["id"]):
        k=e["kind"]
        if k in ISSUES:
            d=e["data"]
            serials[d["bank"]]=max(serials[d["bank"]],d["serial"])
            if k in PRIVATE and not access:
                continue
            src=sources.get(e["parent"])
            if src:
                registry[e["id"]]=dict(src,serial=d["serial"],id=e["id"],state="Reserved",reason="",replacement=d.get("replacement"))
        if k in STATES and e["parent"] in registry:
            row=registry[e["parent"]]
            row.update(state=e["data"]["status"],reason=e["data"]["reason"])
    instruments={e["data"]["line"]:e["parent"] for e in events if e["kind"] in ("Cheque clearance","Payroll clearance")}
    for row in registry.values():
        # Historical matches predate instrument tracking. A void can never clear.
        link=instruments.get(row["bankLine"])
        if row["state"]=="Void" or (link is not None and link!=row["id"]):
            row.update(cleared=False,clearedOn=None)
        if row["state"]!="Void":
            occupied.add(row["source"])
        if row["reversed"] and row["state"]!="Void":
            row["state"]="Reversed"
    candidates=[x for x in sources.values() if (access or not x["pay"]) and not (x["cleared"] or x["reversed"] or x["source"] in occupied)]
    return dict(ready=candidates,register=list(registry.values()),last=dict(serials),layouts=layouts(events))


def visible(c,events,report,start,end):
    access=staff.permitted(c)
    # The caller already removed private payroll rows and related actions.
    data=projection(c,events,access)
    if not access:
        # A neutral next stock number prevents accidental reuse across departments.
        for k in c.events("Payroll cheque"):
            bank=k["data"]["bank"]
            data["last"][bank]=max(data["last"].get(bank,0),k["data"]["serial"])
    report["reports"]["Cheque register"]=dict(columns="Date|Bank|Number|Payee|Type|Reference|Amount|Status|Cleared|Journal".split("|"),
        rows=[[x["day"],x["bank"],str(x["serial"]),x["payee"],x["kind"],x["ref"],x["amount"],x["state"],"Yes" if x["clearedOn"] and x["clearedOn"]<=end else "No",x["journal"]]
        for x in data["register"] if start<=x["day"]<=end],note="Posted disbursement dates. Reconciled through the report cutoff. Current print status. Void numbers remain in history. Employee cheques require payroll permission.")
    # Cleared is a money heading in the bank report.
    report["reports"]["Cheque register"]["columns"][8]="Reconciled"
    return data


def require_voided(c,journal):
    events=c.events()
    removed={e["parent"] for e in events if e["kind"] in STATES and e["data"]["status"]=="Void"}
    require(not any(e["journal"]==journal and e["kind"] in ISSUES and e["id"] not in removed for e in events),
            "Void the related cheque numbers in Cheques before reversing this payment. Confirm any bank cancellation separately.")


def dispatch(c,p):
    today=date.today().isoformat()
    a=p["action"]
    require(c.info["currency"] in ("CAD","USD"),"Use CAD or USD cheque stock in the ledger currency.")
    events=c.events()
    if a=="chequeLayout":
        bank=c.account(p.get("bank"),controls=["bank"])
        data=dict(bank=bank,layout=choice(p.get("layout"),FORMATS),dateStyle=choice(p.get("dateStyle"),["YYYYMMDD","DDMMYYYY","MMDDYYYY"]),
                  template=field(p,"template",65))
        for key in ("shiftX","shiftY","dateX","dateY","nameX","nameY","amountX","amountY","wordsX","wordsY","memoX","memoY"):
            v=money(p.get(key) or "0",zero=True,signed=True)
            require(abs(v)<=1000,"Alignment offsets must be between -10 and 10 millimetres.")
            data[key]=v
        return dict(event=c.event("Cheque layout",today,data))
    snapshot=projection(c,events,staff.permitted(c))
    ids=p.get("ids")
    require(isinstance(ids,list) and 1<=len(ids)<=40,"Select 1 to 40 cheques.")
    ids=[number(v) for v in ids]
    require(len(set(ids))==len(ids),"Select each payment just once.")
    result=[]
    if a=="issueCheques":
        bank=c.account(p.get("bank"),controls=["bank"])
        serial=number(p.get("serial"),999999999)
        require(serial+len(ids)-1<=999999999,"Check the cheque numbers.")
        require(p.get("verified")=="yes","Confirm the cheque stock, payment method and first number.")
        available={x["source"]:x for x in snapshot["ready"]}
        used={(x["data"]["bank"],x["data"]["serial"]) for x in events if x["kind"] in ISSUES}
        for ident in ids:
            x=available.get(ident)
            require(x and x["bank"]==bank,"Payment unavailable, already numbered, reversed, reconciled or from a different account.")
            require((bank,serial) not in used,"This bank already used a cheque number in the selected sequence. Check the register.")
            prev=next((v["id"] for v in reversed(snapshot["register"]) if v["source"]==ident),None)
            kind="Payroll cheque" if x["pay"] else "Cheque"
            data=dict(bank=bank,serial=serial,replacement=prev)
            result.append(c.event(kind,today,data,bank+"-"+str(serial),x["journal"],ident))
            serial+=1
    else:
        status=choice(p.get("status"),["Print requested","Printed","Void"])
        reason=field(p,"reason",180,True)
        register={x["id"]:x for x in snapshot["register"]}
        for ident in ids:
            x=register.get(ident)
            require(x and not x["cleared"] and x["state"] not in ("Void","Reversed"),"This cheque cannot be changed. Check permission, bank matching and current status.")
            if status=="Void":
                require(reason and p.get("verified")=="yes","Explain the void and confirm the original can no longer be used.")
            if status=="Print requested":
                require(x["state"]!="Printed","Use a new stock number after voiding a printed cheque.")
                require(x["state"]=="Reserved" or reason,"Record why the same sheet can safely be retried.")
                require(p.get("verified")=="yes","Confirm the stock is aligned, the number matches and the cheque has not been issued.")
            if status=="Printed":
                require(x["state"]=="Print requested","Request printing and inspect the result first.")
            kind="Payroll cheque action" if x["pay"] else "Cheque action"
            result.append(c.event(kind,today,dict(status=status,reason=reason),journal=x["journal"],parent=ident))
    return dict(ids=result)



def instruments(c):
    """Expose cheque identities for matching without payee or earnings details."""
    events=c.events()
    if not any(x["kind"] in ISSUES for x in events): return []
    return [dict(line=r["bankLine"],bank=r["bank"],serial=r["serial"],active=r["state"] not in ("Void","Reversed"))
            for r in projection(c,events,True)["register"] if r["bankLine"]]


def statement_numbers(row,known):
    """Check both sources. A matching memo must not hide a conflicting reference."""
    import re
    data=row["data"]
    if data["amount"]>=0:
        return []
    ref=data.get("reference",row["ref"]).split("/",1)[-1].strip()
    serials=[]
    pattern=r"\b(?:cheque|check|chq|ck)[\s-]*(?:no\.?)?[\s#:-]*(\d{1,9})\b"
    for value in (data["memo"].strip(),ref):
        serials.extend(int(v) for v in re.findall(pattern,value,re.I|re.ASCII))
        if re.fullmatch(r"[0-9]{1,9}",value) and int(value) in known:
            serials.append(int(value))
    return list(dict.fromkeys(s for s in serials if s))


def record_clearances(c,checked,closing,end):
    """Remember the active instrument on the date the statement is confirmed."""
    events=c.events()
    if not any(x["kind"] in ISSUES for x in events):
        return
    from collections import defaultdict
    by_line=defaultdict(list)
    for row in projection(c,events,True)["register"]:
        if row["state"] not in ("Void","Reversed"):
            by_line[row["bankLine"]].append(row)
    for bankrow,line in checked:
        numbered=by_line.get(line,[])
        if len(numbered)!=1:  # legacy grouped bank movements have no individual selection
            continue
        entry=numbered[0]
        kind="Payroll clearance" if entry["pay"] else "Cheque clearance"
        c.event(kind,end,dict(line=line,row=bankrow,statement=closing,serial=entry["serial"]),
                ref=str(line),parent=entry["id"])
