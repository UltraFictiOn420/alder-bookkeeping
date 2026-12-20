"""Open items and immutable allocations. Input prices are exclusive of tax."""
import re
from decimal import Decimal
from datetime import date
from . import commerce
from .core import choice, number, require, day, field, money, rounded, REGIONS, CURRENCIES

TAX_TYPES = {"CA":["GST","HST","PST","QST","RST"], "US":["State","County","City","District","Local","Use"]}
NO_TAX = {"CA":["Zero-rated","Exempt","Outside scope","Not registered"],
          "US":["Exempt","Resale","Outside scope","No tax due"]}
REGIONAL = {"PST":{"BC","SK"},"RST":{"MB"},"QST":{"QC"},"HST":{"ON","NS","PE","NB","NL"}}


def rate(v, percent=False):
    require(isinstance(v,str) and re.fullmatch(r"[0-9]{1,5}(\.[0-9]{1,8})?",v)
            and 0 < Decimal(v) <= (100 if percent else 99999),"Enter a positive rate with up to eight decimals.")
    return Decimal(v)


def tax_rule(c,p):
    c.allow("Owner","Reviewer")
    country = c.info["country"]
    region = choice(p.get("region"),REGIONS[country],"jurisdiction")
    end = day(p["end"]) if p.get("end") else ""
    start = day(p.get("day"))
    require(not end or end>=start,"The last effective date precedes the first.")
    source = field(p,"source",500)
    require(re.fullmatch(r"https://[A-Za-z0-9.-]+/[^\s]*",source),"Enter an HTTPS authority link with its page path.")
    verified = day(p.get("verified"))
    require(verified<=date.today().isoformat(),"The verification date cannot be in the future.")
    components = p.get("components")
    require(isinstance(components,list) and 1<=len(components)<=8,"Add one to eight tax components.")
    parts = []
    for item in components:
        require(isinstance(item,dict),"Check each tax component.")
        typ = choice(item.get("type"),TAX_TYPES[country],"tax type for this country")
        if typ in REGIONAL:
            require(region in REGIONAL[typ],"This provincial tax does not match the selected region.")
        if typ=="GST":
            require(region not in REGIONAL["HST"],"Check the harmonised treatment in this region.")
        require(typ not in [r["type"] for r in parts], "Combine rates of the same authority type.")
        parts.append(dict(type=typ,rate=str(rate(item.get("rate"),True))))
    require(sum(Decimal(x["rate"]) for x in parts)<=100,"Combined tax exceeds 100%.")
    require(len(parts)==1 or all(x["type"]!="Use" for x in parts),"Record use tax on a separate purchase.")
    name, version = field(p,"name",65),field(p,"version",20)
    data = dict(name=name,country=country,region=region,end=end,source=source,verified=verified,
                version=version,components=parts,scope=field(p,"scope",180),entity=c.info["config"]["structure"])
    return c.event("Rule",start,data,ref=name+" / "+version)


def approve(c,p):
    c.allow("Owner","Reviewer")
    rule = c.get(p.get("id"),"Rule")
    require(p.get("confirm")=="APPROVE","Confirm the rate, basis, registration and authority before approval.")
    return c.event("Approval",date.today().isoformat(),{"rule":rule["id"]},ref=str(rule["id"]),parent=rule["id"])


def tax(c,p,net,sale):
    typ = field(p,"tax",60)
    note = field(p,"evidence",200)
    if typ in NO_TAX[c.info["country"]]:
        require(not p.get("recover"),"There is no tax to recover.")
        return dict(treatment=typ,evidence=note,parts=[],tax=0,recover=0,use=0)
    rule = c.get(typ,"Rule")
    r = rule["data"]
    require(c.events("Approval",rule["id"]),"This rule needs review and approval before use.")
    require(rule["day"]<=p["day"] and (not r["end"] or p["day"]<=r["end"]),"This rule is outside its effective dates.")
    require(r["country"]==c.info["country"],"Wrong tax country.")
    parts = []
    for part in r["components"]:
        amount = rounded(Decimal(net)*Decimal(part["rate"])/100)
        recover = bool(p.get("recover") and part["type"] in ("GST","HST","QST"))
        require(not sale or part["type"]!="Use","Self-assessed use tax belongs on a purchase.")
        parts.append({**part,"amount":amount,"recover":amount if recover else 0})
    recover = sum(x["recover"] for x in parts)
    require(not p.get("recover") or (not sale and recover>0),"Only eligible Canadian input tax can be recovered.")
    return dict(treatment=rule["ref"], evidence=note,rule=rule["id"],snapshot=r,parts=parts,
                tax=sum(x["amount"] for x in parts),recover=recover,
                use=sum(x["amount"] for x in parts if x["type"]=="Use"))


def quote(c,p,currency):
    choice(currency,CURRENCIES,"currency")
    if currency==c.info["currency"]:
        require(p.get("rate","") in ("","1","1.0","1.00"),"Use a rate of one for the functional currency.")
        return Decimal(1),"Identity"
    return rate(p.get("rate")),field(p,"quote",140)


def open_item(event,children):
    d = event["data"]
    remaining,carrying = d["gross"],d["carrying"]
    for x in children:
        if x["parent"]==event["id"] and x["kind"] in ("Payment","Credit"):
            remaining -= x["data"]["original"]
            carrying -= x["data"]["carrying"]
    return remaining,carrying


def issue(c,p):
    typ = choice(p.get("kind"),["Invoice","Bill","Expense"])
    sale = typ=="Invoice"
    contact = c.get(p.get("contact"), "Customer" if sale else "Supplier")
    when = day(p.get("day"))
    due = day(p.get("due")) if typ!="Expense" else when
    require(due>=when,"The due date cannot precede the document.")
    items,net=commerce.items_for(c,p,sale)
    code=items[0]["code"] if items else c.account(p.get("code"),["Revenue" if sale else "Expense"],[""])
    ref = field(p,"ref",45)
    storage_ref=ref
    if typ=="Bill":
        # Original v1 references remain unchanged. The new key is longer than the old 45-char limit.
        from .core import digest
        duplicate=next((x for x in c.events("Bill") if x["data"]["contact"]==contact["id"]
                        and x["ref"].casefold()==ref.casefold()),None)
        if duplicate:
            require(False,f"Bill {ref} already exists for this supplier. Open document #{duplicate['id']} in Purchases.",409)
        storage_ref="bill/"+str(contact["id"])+"/"+digest(ref.casefold().encode())
    memo = field(p,"memo",140)
    curr = p.get("currency",c.info["currency"])
    fx,source = quote(c,p,curr)
    order_id=commerce.validate_conversion(c,p,items,contact["id"],typ,curr)
    t = tax(c,p,net,sale)
    gross = net+t["tax"]-t["use"]
    require(0<gross<=999_999_999_999,"Document total exceeds the limit.")
    repeated=None
    if not sale:
        other="Expense" if typ=="Bill" else "Bill"
        hit=next((x for x in c.events(other) if x["data"]["contact"]==contact["id"] and x["ref"].casefold()==ref.casefold()),None)
        if hit and hit["data"]["gross"]==gross and hit["data"]["currency"]==curr:
            require(str(hit["id"])==str(p.get("distinctFrom")) and p.get("distinct")=="yes",
                    f"This supplier already has {other} {ref}. Attach a receipt to the existing document or confirm a distinct purchase.",409)
            repeated=dict(source=hit["id"],reason=field(p,"distinctReason",210))
    carrying = rounded(fx*gross)
    tax_value = rounded(fx*t["tax"])
    recovery = rounded(fx*t["recover"])
    use = rounded(fx*t["use"])
    require(carrying>0 and (not sale or carrying>tax_value) and (sale or carrying+use>recovery),
            "The exchange rate rounds the amount too small for this document.")
    if sale:
        lines = [("1100",carrying),*commerce.allocate(items,tax_value-carrying,code),("2100",-tax_value)]
    else:
        counter = "2000" if typ=="Bill" else c.account(p.get("bank"),controls=["bank","card"])
        lines = [*commerce.allocate(items,carrying+use-recovery,code),("1300",recovery),(counter,-carrying),("2100",-use)]
    tag = field(p,"tag",60,True)
    j = c.post(when,f"{ref} · {contact['ref']} · {memo}",typ,[l for l in lines if l[1]],tag)
    eid=c.event(typ,when,dict(items=items,distinctPurchase=repeated,order=order_id,address=commerce.latest(c,contact)["data"]["address"],contact=contact["id"],name=contact["ref"],due=due,code=code,memo=memo,
                   currency=curr,rate=str(fx),quote=source,net=net,gross=gross,carrying=carrying,
                   treatment=t,taxValue=tax_value,recovery=recovery,tag=tag,**({"supplierRef":ref} if typ=="Bill" else {})),ref=storage_ref,journal=j,parent=contact["id"])
    if order_id:
        c.event("Order closed",when,dict(status="Converted",document=eid),str(order_id),j,order_id)
    return eid


def settle(c,p):
    doc = c.get(p.get("id"),"Invoice","Bill")
    sale = doc["kind"]=="Invoice"
    d = doc["data"]
    when = day(p.get("day"))
    allocations = [x for x in c.events(parent=doc["id"]) if x["kind"] in ("Payment","Credit")]
    require(when>=max([doc["day"]]+[x["day"] for x in allocations]), "Use a date on or after the last document activity.")
    remaining,carrying = open_item(doc,allocations)
    require(remaining>0,"This document has been settled.")
    ref = field(p,"ref",60)
    if p["action"]!="credit":
        require(not any(x["ref"].casefold()==ref.casefold() for x in c.events("Payment")),"This payment reference is already used. Give this bank movement its own unique reference.",409)
    if p["action"]=="credit":
        require(not allocations,"A full credit requires a completely unpaid document.")
        lines = [(x["code"],-x["amount"]) for x in c.db.execute(
                 "SELECT * FROM lines WHERE book=? AND journal=?",(c.id,doc["journal"]))]
        j = c.post(when,f"Credit {ref} · {doc['ref']}", "Credit",lines,d["tag"])
        return c.event("Credit",when,dict(original=remaining,carrying=carrying,reason=field(p,"memo")),
                       ref=ref,journal=j,parent=doc["id"])
    amount = money(p.get("amount"))
    require(amount<=remaining,"The amount exceeds the open balance.")
    fx,source = quote(c,p,d["currency"])
    cash = rounded(fx*amount)
    cleared = carrying if amount==remaining else rounded(Decimal(carrying)*amount/remaining)
    require(cash>0 and cleared>0 and (amount==remaining or cleared<carrying),
            "This payment would leave a rounding residual. Adjust the amount.")
    sign = 1 if sale else -1
    lines = [(c.account(p.get("bank"),controls=["bank"]),sign*cash),("1100" if sale else "2000",-sign*cleared)]
    gain = (cash-cleared)*sign
    if gain:
        lines.append(("4900",-gain))
    j = c.post(when,f"{ref} · {doc['ref']} · {d['name']}","Receipt" if sale else "Payment",lines,d["tag"])
    return c.event("Payment",when,dict(original=amount,carrying=cleared,currency=d["currency"],cash=cash,
                   rate=str(fx),quote=source,gain=gain),ref=ref,journal=j,parent=doc["id"])


def trade(c,p):
    a = p["action"]
    if a=="contact":
        typ = choice(p.get("kind"), ["Customer","Supplier"])
        event = c.event(typ,date.today().isoformat(),commerce.contact_info(p),ref=field(p,"name",90))
    elif a=="rule":
        event = tax_rule(c,p)
    elif a=="approve":
        event = approve(c,p)
    elif a=="issue":
        event = issue(c,p)
    else:
        event = settle(c,p)
    return {"event":event}
