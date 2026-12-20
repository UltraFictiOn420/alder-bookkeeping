"""Itemized trade documents, pre-posting orders, contact snapshots and transfers."""
import re
from datetime import date
from .core import require, field, choice, day, number, money, CURRENCIES, MAX

ORDER_TYPES=("Quote","Sales order","Purchase order")
CONTACT_FIELDS=("email","address","phone","person","mobile","terms","website","taxNote","notes","reference")
ACTIONS=("order","cancelOrder","changeContact","transfer")


def contact_info(p):
    data={k:field(p,k,180,True) for k in CONTACT_FIELDS}
    require(not data["email"] or re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",data["email"]),"Check the contact email.")
    return data


def latest(c,contact):
    return max([contact]+c.events("Contact update",contact["id"]),key=lambda x:x["id"])


def change_contact(c,p):
    person=c.get(p.get("id"),"Supplier","Customer")
    require(number(p.get("contactVersion"))==latest(c,person)["id"],"Reopen this contact to see the latest version.")
    return c.event("Contact update",date.today().isoformat(),dict(contact_info(p),change=field(p,"change",150)),parent=person["id"])


def items_for(c,p,sale):
    rows=p.get("items")
    if rows is None:
        return [],money(p.get("amount"))
    require(isinstance(rows,list) and 1<=len(rows)<=60,"Enter 1 to 60 document lines.")
    items=[]
    for row in rows:
        require(isinstance(row,dict),"Review each item.")
        code=c.account(row.get("code"),["Revenue" if sale else "Expense"],[""])
        qty=money(row.get("qty"))
        price=money(row.get("price"))
        discount=money(row.get("discount") or "0",zero=True)
        require(discount<10000,"A discount must be at least zero and less than 100 percent.")
        # Exact integer arithmetic. Round the extended, discounted line to cents once.
        net=(qty*price*(10000-discount)+500000)//1000000
        require(0<net<=MAX,"Check item quantity, price and discount. The line must be at least a cent.")
        items.append(dict(code=code,item=field(row,"item",150),qty=qty,price=price,discount=discount,net=net))
    total=sum(x["net"] for x in items)
    require(total<=MAX,"Document subtotal exceeds the limit.")
    return items,total


def allocate(items,total,code):
    """Split functional value by net weight with deterministic largest remainders."""
    if not items:
        return [(code,total)]
    sign=-1 if total<0 else 1
    denom=sum(x["net"] for x in items)
    weights=[divmod(abs(total)*x["net"],denom) for x in items]
    result=[q for q,r in weights]
    for i in sorted(range(len(result)),key=lambda k:-weights[k][1])[:abs(total)-sum(result)]:
        result[i]+=1
    require(all(result),"An item is too small after currency conversion. Check the exchange rate or combine lines.")
    return [(row["code"],sign*result[i]) for i,row in enumerate(items)]


def order(c,p):
    kind=choice(p.get("kind"),ORDER_TYPES)
    sale=kind!="Purchase order"
    contact=c.get(p.get("contact"),"Customer" if sale else "Supplier")
    items,net=items_for(c,p,sale)
    require(items,"Add at least one item.")
    when,expires=day(p.get("day")),day(p.get("expires"))
    require(when<=expires,"Choose a valid end or delivery date.")
    return c.event("Order",when,dict(kind=kind,contact=contact["id"],name=contact["ref"],address=latest(c,contact)["data"]["address"],
        memo=field(p,"memo",140),expires=expires,items=items,net=net,currency=choice(p.get("currency"),CURRENCIES),
        tag=field(p,"tag",60,True)),ref=field(p,"ref",45),parent=contact["id"])


def open_order(c,ident,when):
    order=c.get(ident,"Order")
    require(when>=order["day"],"Use a date on or after this order.")
    require(not c.events("Order closed",order["id"]),"This order was already converted or cancelled.")
    return order


def validate_conversion(c,p,items,contact,kind,currency):
    if not p.get("order"):
        return None
    e=open_order(c,p["order"],p["day"])
    d=e["data"]
    require(kind==("Bill" if d["kind"]=="Purchase order" else "Invoice"),"This conversion must use the correct document type.")
    require(d["contact"]==contact and d["currency"]==currency and d["items"]==items,
            "Conversion must preserve the original contact, currency and line items. Cancel and replace a changed order.")
    require(d["kind"]!="Quote" or p["day"]<=d["expires"],"The quote expired. Agree a new quote before invoicing.")
    return e["id"]


def transfer(c,p):
    source=c.account(p.get("fromBank"),controls=["bank"])
    target=c.account(p.get("toBank"),controls=["bank","card"])
    require(source!=target,"Select two different accounts.")
    ref,when,memo=field(p,"ref",45),day(p.get("day")),field(p,"memo",140)
    amount=money(p.get("amount"))
    fee=money(p.get("fee") or "0",zero=True)
    lines=[(source,-amount-fee),(target,amount)]
    if fee:
        lines.append((c.account(p.get("feeCode"),["Expense"],[""]),fee))
    j=c.post(when,ref+" - "+memo,"Journal",lines)
    return c.event("Transfer",when,dict(fromBank=source,toBank=target,fee=fee,amount=amount,memo=memo),ref,j)


def dispatch(c,p):
    action=p["action"]
    if action=="order":
        eid=order(c,p)
    elif action=="cancelOrder":
        e=open_order(c,p.get("id"),day(p.get("day")))
        eid=c.event("Order closed",p["day"],dict(status="Cancelled",reason=field(p,"reason",160)),str(e["id"]),parent=e["id"])
    elif action=="transfer":
        eid=transfer(c,p)
    else:
        eid=change_contact(c,p)
    return {"event":eid}

