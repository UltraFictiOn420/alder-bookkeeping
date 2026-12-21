"""Trade and staff schedules derived from immutable source events."""
from collections import defaultdict
from datetime import date
from .core import decimal_text


def schedules(report,events,children,documents,lines,start,end,money):
    aging=defaultdict(lambda:[0,0,0,0,0])
    trade=defaultdict(lambda:[0,0,0])
    detail,orders,payments,transfers=[],[],[],[]
    byid={e["id"]:e for e in events}
    reversed_j={l["reversal"]:l for l in lines if l["reversal"]}
    for e in documents:
        d=e["data"]
        if e["open"]:
            bucket=sum(e["late"]>threshold for threshold in (0,30,60,90))
            aging[e["kind"],d["name"],d["currency"]][bucket]+=e["open"]
        if d.get("opening"):continue
        corrections=[x for x in children[e["id"]] if x["kind"] in ("Credit","Supplier credit")]
        if e["journal"] in reversed_j:
            corrections.append(reversed_j[e["journal"]])
        for tx in [e]+corrections:
            if tx["day"]<start:
                continue
            sign=1 if tx==e else -1
            numbers=trade[e["kind"]=="Invoice",d["name"],d["currency"]]
            piece=tx.get("data",{})
            if piece.get("portion"):
                numbers[0]-=piece["net"]
                numbers[1]-=piece["original"]
                numbers[2]-=piece["carrying"]
                detail.append([tx["day"],e["ref"],"Correction",d["name"],d["code"],piece["reason"],d["currency"],"-1.00",piece["net"],"0.00",-piece["net"],tx["journal"]])
                continue
            numbers[0]+=sign*d["net"]
            numbers[1]+=sign*d["gross"]
            numbers[2]+=sign*d["carrying"]
            for line in d.get("items") or [dict(code=d["code"],item=d["memo"],qty=100,price=d["net"],discount=0,net=d["net"])]:
                detail.append([tx["day"],e["ref"],e["kind"] if sign==1 else "Correction",d["name"],line["code"],line["item"],
                               d["currency"],decimal_text(sign*line["qty"]),line["price"],decimal_text(line["discount"]),sign*line["net"],tx["journal"]])
    for e in events:
        k,d=e["kind"],e["data"]
        if k=="Order" and not any(x["kind"]=="Order closed" for x in children[e["id"]]):
            status="Expired" if d["kind"]=="Quote" and d["expires"]<end else "Open"
            orders.append([e["day"],d["kind"],e["ref"],d["name"],d["expires"],status,d["currency"],d["net"]])
        if e["day"]<start:
            continue
        if k=="Payment":
            source=byid[e["parent"]]
            sign=1 if source["kind"]=="Invoice" else -1
            payments.append([e["day"],e["ref"],source["ref"],source["data"]["name"],d["currency"],sign*d["original"],sign*d["cash"],d["gain"],e["journal"]])
        if k=="Transfer":
            transfers.append([e["day"],e["ref"],d["fromBank"],d["toBank"],d["amount"],d["fee"],"Reversed" if e["journal"] in reversed_j else "Posted",e["journal"]])
    bands=["Current","1-30","31-60","61-90","91+","Total open"]
    money.update(bands+["Unit price","Bank movement","FX gain","Fee"])
    for sale in (True,False):
        kind="Invoice" if sale else "Bill"
        report("Customer aging summary" if sale else "Supplier aging summary","Party|Currency|"+"|".join(bands),
               [[name,curr,*nums,sum(nums)] for (k,name,curr),nums in sorted(aging.items()) if k==kind],
               "Outstanding amounts by days overdue, in document currency at the cutoff.")
        report("Sales by customer" if sale else "Purchases by supplier","Party|Currency|Net|Gross|Carrying",
               [[name,curr,*nums] for (flag,name,curr),nums in sorted(trade.items()) if sale==flag],
               "Issued amounts less dated corrections. Net and gross use document currency. Carrying uses ledger currency.")
    report("Document lines","Date|Document|Type|Party|Account|Description|Currency|Quantity|Unit price|Discount %|Net|Journal",
           sorted(detail),"One row per item before tax. Single-amount documents use a quantity of one. Corrections carry a negative quantity.")
    report("Open quotes and orders","Date|Type|Reference|Party|Through|Status|Currency|Net",orders,"Unconverted documents at cutoff. Amounts exclude tax.")
    report("Receipts and payments","Date|Reference|Document|Party|Currency|Original|Bank movement|FX gain|Journal",payments,
           "Settlements only. Receipts are positive. Bank movements and exchange gains use ledger currency.")
    report("Bank transfers","Date|Reference|From|To|Amount|Fee|Status|Journal",transfers,"Original transfers in the period with reversal status as of the cutoff.")


def staff_schedules(report,events,people,start,end):
    byid={x["id"]:x for x in events}
    earnings,leave,components=[],[],[]
    for e in events:
        if e["day"]<start or e["day"]>end:
            continue
        k,d=e["kind"],e["data"]
        if k=="Leave change":
            p=people[e["parent"]]
            leave.append([e["day"],p["code"],p["first"]+" "+p["last"],d["bank"],"Adjustment",decimal_text(d["hours"]),d["note"]])
        if k not in ("Pay detail","Pay cancellation"):
            continue
        sign=1 if k=="Pay detail" else -1
        if sign<0:
            d=byid[d["detail"]]["data"]
        ref=byid[d["batch"]]["ref"]
        for bank in ("vacation","sick"):
            for reason,n in [("Earned",d[bank+"Credit"]),("Used",-d[bank])]:
                if n:
                    leave.append([e["day"],d["code"],d["name"],bank,reason if sign==1 else "Reverse "+reason.lower(),decimal_text(n*sign),ref])
        earnings.append([e["day"],d["code"],d["name"],d["department"],ref,*[sign*d[k] for k in ("base","otPay","leavePay","otherPay","adjustment","gross")],e["journal"]])
        for key in ("employee","employer"):
            for field,value in d[key].items():
                if value:
                    components.append([e["day"],d["code"],d["name"],ref,key,field,sign*value,e["journal"]])
    report["moneyColumns"]=sorted(set(report["moneyColumns"])|{"Base pay","Overtime pay","Leave pay","Other pay","Adjustment"})
    report["reports"].update({
        "Employee roster":dict(columns="Employee|Name|Status|Job|Department|Region|Hire date|Last day|Basis|Cycle".split("|"),
             rows=[[p["code"],p["first"]+" "+p["last"],p["status"],p["job"],p["department"],p["region"],p["hire"],p["end"],p["basis"],p["cycle"]] for p in people.values()],
             note="Current employee directory. Excludes residential, banking and government reference information."),
        "Employee pay breakdown":dict(columns="Date|Employee|Name|Department|Reference|Base pay|Overtime pay|Leave pay|Other pay|Adjustment|Gross|Journal".split("|"),
             rows=earnings,note="Individual run earnings, including signed corrections. Salary includes paid leave."),
        "Deductions by employee":dict(columns="Date|Employee|Name|Reference|Side|Component|Amount|Journal".split("|"),
             rows=components,note="Verified inputs for individual runs and their reversals. Group journals are reported separately."),
        "Leave activity":dict(columns="Date|Employee|Name|Leave bank|Change type|Hours|Reference".split("|"),
             rows=leave,note="Changes in the selected dates. Positive adds hours, negative deducts hours. Excludes opening balances.")
    })

