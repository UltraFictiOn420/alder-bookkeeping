"""Dated, additive corrections. Original bank links and payment rows are never replaced."""
from decimal import Decimal
from .core import day,number,money,rounded,field,require,rows
from .trade import open_item

ALLOC=("Credit","Payment","Move out","Move in","Credit applied")


def matches(c):
    result=rows(c.db,"SELECT * FROM matches WHERE book=?",c.id)
    changes={}
    for event in sorted(c.events("Match correction"),key=lambda e:e["id"]):
        for link in event["data"]["after"]:changes[link["row"]]=link["line"]
    for row in result:
        row["line"]=changes.get(row["bankrow"],row["line"])
    return result


def swap(c,p):
    c.allow("Owner","Reviewer")
    ids=(number(p.get("first")),number(p.get("second")))
    require(ids[0]!=ids[1],"Choose two different rows.")
    before=[]
    all_links=matches(c)
    closing=None
    for i,rid in enumerate(ids):
        hit=[x for x in all_links if x["bankrow"]==rid]
        require(len(hit)==1,"Only individually matched rows can be exchanged.")
        link=hit[0]
        require(not closing or link["closing"]==closing,"Choose two rows on the same statement.")
        closing=link["closing"]
        row=c.get(rid,"Bank row")
        line=c.db.execute("SELECT l.*,j.day,j.memo FROM lines l JOIN journals j ON j.id=l.journal WHERE l.id=? AND l.book=?",(link["line"],c.id)).fetchone()
        require(line and line["amount"]==row["data"]["amount"] and line["code"]==row["data"]["bank"],"This is not a simple match.")
        require(line["id"]==number(p.get("line"+str(i))),"These matches changed. Open the statement again.")
        require(min(row["day"],line["day"])>c.info["locked"],"A matched entry is locked.")
        before.append(dict(row=rid,line=link["line"],amount=line["amount"],memo=line["memo"],description=row["data"]["memo"]))
    stmt=c.get(closing,"Reconciliation")
    when=day(p.get("day"))
    require(stmt["day"]>c.info["locked"] and when>=stmt["day"],"Use an open statement and a correction date on or after it.")
    require(before[0]["amount"]==before[1]["amount"],"Swap equal-value movements only.")
    from .cheques import instruments
    require(not any(x["line"] in {r["line"] for r in before} for x in instruments(c)) and
        not any(x["row"] in ids for x in stmt["data"].get("decisions",[])),"Use the cheque register to review numbered payments.")
    prior=None
    checked=[]
    for record in c.events("Reconciliation"):
        d=record["data"]
        if d["bank"]!=stmt["data"]["bank"] or record["day"]<stmt["day"]:continue
        affected={x["bankrow"] for x in all_links if x["closing"]==record["id"]}
        movement=sum(c.get(row,"Bank row")["data"]["amount"] for row in affected)
        require((prior is None or prior==d["opening"]) and d["opening"]+movement==d["ending"],"Statement totals changed. Review this account.")
        checked.append(record["id"])
        prior=d["ending"]
    after=[dict(row=ids[i],line=before[1-i]["line"]) for i in (0,1)]
    return dict(event=c.event("Match correction",when,dict(before=before,after=after,reason=field(p,"reason",220),checked=checked),parent=closing))


def open_at(c,doc,when):
    history=[e for e in c.events(parent=doc["id"]) if e["kind"] in ALLOC]
    require(when>=max([doc["day"]]+[e["day"] for e in history]) and when>c.info["locked"],"Use an open date after all document activity.")
    return open_item(doc,history)[0]


def move(c,p):
    c.allow("Owner","Reviewer")
    when=day(p.get("day"))
    transfer=c.get(p.get("id"),"Payment")
    source=c.get(transfer["parent"],"Invoice","Bill")
    prior=sorted([x for x in c.events("Move in") if x["data"]["payment"]==transfer["id"]],key=lambda x:x["id"])
    if prior:
        source=c.get(prior[-1]["parent"],source["kind"])
    target=c.get(p.get("target"),source["kind"])
    require(number(p.get("source"))==source["id"] and source["id"]!=target["id"] and source["parent"]==target["parent"],
            "Choose the current source and another document for the same party.")
    require(source["data"]["currency"]==target["data"]["currency"]==c.info["currency"],"Only domestic allocations can be reassigned.")
    open_at(c,source,when)
    value=transfer["data"]["original"]
    require(open_at(c,target,when)>=value,"The target balance cannot absorb this payment.")
    require(not any(e["parent"]==source["id"] for e in c.events("Supplier credit")),"Resolve the supplier credit before moving payments.")
    reason=field(p,"reason",220)
    for doc,sign,kind in [(source,-1,"Move out"),(target,1,"Move in")]:
        eid=c.event(kind,when,dict(payment=transfer["id"],original=sign*value,carrying=sign*value,reason=reason,
           source=source["ref"],target=target["ref"]),journal=transfer["journal"],parent=doc["id"])
    return dict(event=eid)


def credit(c,p,doc,remaining,allocations):
    d=doc["data"]
    require(not d.get("opening"),"Opening items require a review of the source schedule.")
    when=day(p.get("day"))
    ref=field(p,"ref",60)
    memo=field(p,"memo")
    sale=doc["kind"]=="Invoice"
    if not p.get("amount"):
        require(not allocations,"Enter the amount to credit on a document with earlier activity.")
    amount=money(p["amount"]) if p.get("amount") else remaining
    require(amount>0,"Specify a positive amount.")
    advance=not sale and not remaining
    require(advance or amount<=remaining,"The credit exceeds the open balance.")
    previous=[x for x in c.events(parent=doc["id"]) if x["kind"] in ("Credit","Supplier credit")]
    total=sum(x["data"]["original"] for x in previous)
    require(total+amount<=d["gross"],"Credits exceed the original amount.")
    full=amount==d["gross"] and not advance
    tax=d["treatment"]
    impact={}
    if full:
        lines=[(x["code"],-x["amount"]) for x in c.db.execute(
                  "SELECT * FROM lines WHERE book=? AND journal=?",(c.id,doc["journal"]))]
        carrying=d["carrying"]
    else:
        require(d["currency"]==c.info["currency"] and len(tax["parts"])<=1 and not tax["use"] and len(d.get("items") or [])<=1,
                "Partial or paid credits require domestic currency, a single line and at most one ordinary tax component.")
        def share(value):
            return rounded(Decimal(value)*(total+amount)/d["gross"])-rounded(Decimal(value)*total/d["gross"])
        taxpart,recovered=share(d["taxValue"]),share(d["recovery"])
        impact=dict(net=amount-taxpart,taxValue=taxpart,recovery=recovered,portion=True,code=d["code"])
        require(impact["net"]>=0 and taxpart>=0,"Review the credit amount.")
        carrying=amount
        if sale:
            lines=[("1100",-amount),(d["code"],amount-taxpart),("2100",taxpart)]
        else:
            if advance:
                require("1160" in c.accounts and c.accounts["1160"]["control"]=="suppliercredit","Account 1160 is unavailable. Review the chart.")
            lines=[("1160" if advance else "2000",amount),(d["code"],recovered-amount),("1300",-recovered)]
    kind="Supplier credit" if advance else "Credit"
    j=c.post(when,f"{kind} {ref} · {doc['ref']}",kind,[r for r in lines if r[1]],d["tag"])
    item=c.event(kind,when,dict(original=amount,carrying=carrying,reason=memo,**impact),ref=ref,journal=j,parent=doc["id"])
    choice=p.get("returnTo","price")
    require(choice in ("price","restock","damaged"),"Choose how to handle goods.")
    if choice!="price":
        require(sale and full,"Physical returns require a full invoice credit.")
        issue=c.get(p.get("stock"),"Stock")
        stock=issue["data"]
        require(stock["units"]<0 and not c.events("Return decision",issue["id"]),"Choose an unused stock issue.")
        require(when>=max(x["day"] for x in c.events("Stock") if x["data"]["sku"]==stock["sku"]),"Use a date after all stock activity.")
        if choice=="restock":
            cost=-stock["value"]
            journal=c.post(when,"Stock returned · "+ref,"Stock",[("1200",cost),("5000",-cost)])
            c.event("Stock",when,dict(stock,units=-stock["units"],value=cost,returnOf=issue["id"]),ref="Return "+ref,journal=journal,parent=item)
        c.event("Return decision",when,dict(disposition=choice,credit=item,reason=memo),parent=issue["id"])
    return item


def dispose(c,p):
    c.allow("Owner","Reviewer")
    credit=c.get(p.get("id"),"Supplier credit")
    require(not c.events("Credit resolution",credit["id"]),"This credit was already used.")
    when=day(p.get("day"))
    reason=field(p,"reason",180)
    ref=field(p,"ref",60)
    require(when>=credit["day"],"Use a date on or after the credit.")
    amount=credit["data"]["original"]
    refund=p.get("target")=="refund"
    if refund:
        account=c.account(p.get("bank"),controls=["bank"])
        kind="Supplier refund"
    else:
        account="2000"
        kind="Credit applied"
        other=c.get(p.get("target"),"Bill")
        require(other["parent"]==c.get(credit["parent"],"Bill")["parent"] and other["data"]["currency"]==c.info["currency"] and
                open_at(c,other,when)>=amount,"Choose an open domestic bill for this supplier with a sufficient balance.")
    j=c.post(when,ref+" · "+reason,kind,[(account,amount),("1160",-amount)])
    if not refund:
        c.event(kind,when,dict(original=amount,carrying=amount,credit=credit["id"]),ref,j,other["id"])
    return dict(event=c.event("Credit resolution",when,dict(kind=kind,target=p["target"],amount=amount,reason=reason),ref,j,credit["id"]))


