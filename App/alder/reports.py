"""Point-in-time projections. Lowercase money columns carry signed minor integers."""
from collections import defaultdict
from datetime import date, timedelta
from .core import day, require
from .service import ledger
from .trade import open_item

MONEY = {"Debit","Credit","Movement","Balance","Amount","Revenue","Expense","Profit","Original","Open","Carrying",
         "Cost","Residual","Book value","Depreciation","Budget","Actual","Variance","Net","Gross","Employer",
         "Deductions","Collected","Recoverable","Opening","Ending","Cleared","Value","Principal","Interest",
         "Proceeds","Payment","Closing","Change","Prior","Difference","Charges","Paid","Tax","Outstanding","Receipts","Payments"}


def projections(c,start,end):
    require(day(start)<=day(end),"The start date cannot be after the end date.")
    lines = ledger(c,end)
    window = [l for l in lines if l["day"]>=start]
    events = [e for e in c.events() if e["day"]<=end]
    children = defaultdict(list)
    for e in events:
        children[e["parent"]].append(e)
    accounts = c.accounts
    total,period,before = [defaultdict(int) for _ in range(3)]
    prev = date.fromisoformat(start)
    compare = (prev - (date.fromisoformat(end)-prev) - timedelta(days=1)).isoformat() if prev.year>1+(date.fromisoformat(end).year-prev.year) else "0001-01-01"
    for l in lines:
        code = l["code"]
        total[code]+=l["amount"]
        if l["day"]>=start:
            if l["kind"]!="Closing":
                period[code]+=l["amount"]
        elif l["kind"]!="Closing" and l["day"]>=compare:
            before[code]+=l["amount"]
    require(sum(total.values())==sum(period.values())==0,"Ledger control failure.",500)
    def group(balances, *kinds):
        return sum(balances[k] for k,a in accounts.items() if a["kind"] in kinds)

    revenue, expense = -group(period,"Revenue"), group(period,"Expense")
    assets = group(total,"Asset")
    liabilities,capital,earnings = -group(total,"Liability"),-group(total,"Equity"),-group(total,"Revenue","Expense")
    bank = [k for k,a in accounts.items() if a["control"]=="bank"]
    cash = sum(total[k] for k in bank)
    cash_change = sum(period[k] for k in bank)
    reports = {}
    def report(name,columns,items,footer=""):
        reports[name]=dict(columns=columns.split("|"),rows=items,note=footer)
    def drcr(v):
        return [max(0,v),max(0,-v)]
    trial,position,income,flows = [],[],[],[]
    for k,a in accounts.items():
        v = total[k]
        kind = a["kind"]
        if v or period[k]:
            trial.append([k,a["name"],kind,*drcr(v)])
        if kind in ("Asset","Liability","Equity"):
            if v:
                position.append([k,a["name"],kind,v if kind=="Asset" else -v])
        elif period[k] or before[k]:
            sign = -1 if kind=="Revenue" else 1
            income.append([k,a["name"],kind,period[k]*sign,before[k]*sign,(period[k]-before[k])*sign])
        if k in bank:
            flows.append([k,a["name"],v-period[k],period[k],v])
    position.append(["","Unclosed earnings","Equity",earnings])
    report("Trial balance","Account|Name|Class|Debit|Credit",trial+[["","Total","",sum(r[3] for r in trial),sum(r[4] for r in trial)]],"Cumulative through the end date.")
    prior_profit = -group(before,"Revenue","Expense")
    report("Income statement","Account|Name|Class|Amount|Prior|Change",
           income+[["","Net income","",revenue-expense,prior_profit,revenue-expense-prior_profit]],
           f"Prior covers the preceding equal number of days from {compare}.")
    report("Balance sheet","Account|Name|Class|Balance",position+[["","Total assets","",assets],["","Liabilities and equity","",liabilities+capital+earnings]],
           "Cumulative. Unclosed earnings include all unclosed years.")
    report("Cash movement","Account|Name|Opening|Movement|Closing",flows+[["","Total",cash-cash_change,cash_change,cash]],
           "Bank and cash bridge. Operating, investing and financing classifications are outside this report.")
    activity, journals, tags, trend = [],{},defaultdict(lambda:[0,0]),{}
    balances = total.copy()
    for l in window:
        balances[l["code"]]-=l["amount"]
    for l in window:
        k,v,j = l["code"],l["amount"],l["journal"]
        balances[k]+=v
        activity.append([l["day"],j,k,accounts[k]["name"],l["memo"],l["tag"],*drcr(v),balances[k]])
        item = journals.setdefault(j,[l["day"],j,l["kind"],l["memo"],l["author"],0,0])
        item[-2]+=max(0,v)
        item[-1]+=max(0,-v)
        m = trend.setdefault(l["day"][:7],[0,0])
        if l["kind"]!="Closing" and accounts[k]["kind"] in ("Revenue","Expense"):
            i = int(accounts[k]["kind"]=="Expense")
            tags[l["tag"] or "Unassigned"][i]+=v if i else -v
            m[i]+=v if i else -v
    report("General ledger","Date|Journal|Account|Name|Description|Dimension|Debit|Credit|Balance",activity,
           "Running balances use a debit-positive sign and include opening balances.")
    report("Journal register","Date|Journal|Type|Description|Author|Debit|Credit",list(journals.values()))
    report("Project & department","Dimension|Revenue|Expense|Profit",[[k,a,b,a-b] for k,(a,b) in tags.items()])
    report("Monthly results","Month|Revenue|Expense|Profit",[[k,a,b,a-b] for k,(a,b) in trend.items()])
    report("Cost of goods sold","Date|Journal|Description|Cost",[[l["day"],l["journal"],l["memo"],l["amount"]] for l in window if l["code"]=="5000" and l["kind"]!="Closing"])
    components=[]
    reversals={l["reversal"]:l for l in lines if l["reversal"]}
    documents,aging,tax,statements = [],{"Invoice":[],"Bill":[]},[],[]
    for e in events:
        d,t = e["data"],e["kind"]
        if t in ("Invoice","Bill","Expense"):
            remaining,carrying = open_item(e,children[e["id"]]) if t!="Expense" else (0,0)
            late=(date.fromisoformat(end)-date.fromisoformat(d["due"])).days
            bucket = "Current" if late<=0 else "1–30" if late<=30 else "31–60" if late<=60 else "61–90" if late<=90 else "91+"
            documents.append({**e,"open":remaining,"balance":carrying,"late":late})
            if remaining:
                aging[t].append([d["name"],e["ref"],d.get("issued",e["day"]),d["due"],bucket,d["currency"],remaining,carrying,e["journal"]])
            if t!="Expense":
                credited=sum(x["data"]["original"] for x in children[e["id"]] if x["kind"] in ("Credit","Credit applied"))
                statements.append([d["name"],("Opening "+t.lower()) if d.get("opening") else t,d.get("issued",e["day"]),e["ref"],d["currency"],d["gross"],d["gross"]-remaining-credited,credited,remaining,e["journal"]])
            if d.get("opening"):continue
            corrections=[x for x in children[e["id"]] if x["kind"] in ("Credit","Supplier credit")]
            if e["journal"] in reversals:
                r=reversals[e["journal"]]
                corrections.append(dict(day=r["day"],journal=r["journal"],ref="Reverse "+e["ref"]))
            for tx in [e]+corrections:
                if tx["day"]<start:
                    continue
                s = 1 if tx==e else -1
                part=tx.get("data",{})
                portion=part.get("portion")
                doc=part if portion else d
                tinfo=d["treatment"]
                for component in tinfo["parts"]:
                    components.append([tx["day"],tx["journal"],tinfo["snapshot"]["region"],tinfo["treatment"],
                                       component["type"],component["rate"]+"%",t,d["currency"],s*doc["net"],
                                       s*(doc["taxValue"] if portion else component["amount"]),s*(doc["recovery"] if portion else component["recover"])])
                tax.append([tx["day"],tx["journal"],tx["ref"],d["treatment"]["treatment"],d["currency"],doc["net"]*s,
                            doc["taxValue"]*s if t=="Invoice" or d["treatment"]["use"] else 0,doc["recovery"]*s])
    for typ,label in [("Invoice","Receivables aging"),("Bill","Payables aging")]:
        report(label,"Party|Document|Issued|Due|Age|Currency|Open|Carrying|Journal",aging[typ],
               "Open is in document currency. Carrying is in functional currency at the cutoff.")
    report("Party statements","Party|Type|Date|Document|Currency|Original|Paid|Credited|Open|Journal",statements,
           "Document currency. Opening rows show the unpaid amount at transfer in Original. Paid is allocated cash since entry. See Supplier credits for later refunds or applications.")
    credits=[]
    for entry in events:
        if entry["kind"]!="Supplier credit":continue
        source=next(e for e in events if e["id"]==entry["parent"])
        step=next((e for e in children[entry["id"]] if e["kind"]=="Credit resolution"),None)
        credits.append([entry["day"],source["data"]["name"],source["ref"],entry["ref"],entry["data"]["original"],
                    step["data"]["kind"] if step else "Available",step["day"] if step else "",entry["journal"]])
    if credits:report("Supplier credits","Date|Party|Document|Reference|Amount|Status|Resolved|Journal",credits)
    report("Tax working paper","Date|Journal|Document|Treatment|Currency|Net|Collected|Recoverable",tax,
           "Exclusive net in original currency. Collected includes self-assessed use tax. Tax amounts are functional.")
    report("Tax by authority","Date|Journal|Region|Version|Authority|Rate|Source|Currency|Net|Tax|Recoverable",
           components,"Original currency for each component. Do not sum the repeated net base across authorities.")
    report("Tax controls","Account|Name|Opening|Movement|Closing",[[k,a["name"],total[k]-period[k],period[k],total[k]]
            for k,a in accounts.items() if a["control"] in ("tax","input")],"Debit positive. Reconcile other adjustments separately before filing.")
    reconciliations = []
    for e in events:
        if e["kind"]=="Reconciliation":
            d=e["data"]
            reconciliations.append([e["day"],d["bank"],d["opening"],d["movement"],d["ending"],d["count"]])
    report("Bank reconciliation","Date|Account|Opening|Cleared|Ending|Rows",reconciliations,"Completed statements through the cutoff.")
    # Show the bridge as of the requested end. A later match cannot erase an outstanding item in this view.
    settled={r[0] for r in c.db.execute("""SELECT m.line FROM matches m JOIN events e ON e.id=m.closing AND e.book=m.book
        WHERE m.book=? AND e.day<=?""",(c.id,end))}
    bridge=[]
    left=[]
    for code,a in accounts.items():
        if a["control"] not in ("bank","card"): continue
        last=next((e for e in reversed(events) if e["kind"]=="Reconciliation" and e["data"]["bank"]==code),None)
        closing=last["data"]["ending"] if last else 0
        remaining=[l for l in lines if l["code"]==code and l["id"] not in settled]
        if not last and not remaining: continue
        net=sum(l["amount"] for l in remaining)
        bridge.append([code,last["day"] if last else "No statement",closing,net,total[code],total[code]-closing-net])
        for l in remaining:
            added=last and l["day"]<=last["day"] and l["journal"]>last["data"].get("lastJournal",10**18)
            left.append([code,l["day"],l["journal"],l["memo"],l["amount"],"Added after reconciliation" if added else "Outstanding"])
    report("Bank to books","Account|Statement end|Cleared|Outstanding|Balance|Difference",bridge,
           "Statement ending plus outstanding items should equal the ledger. Inspect outstanding lines even when the difference is zero.")
    report("Outstanding bank items","Account|Date|Journal|Description|Amount|Status",left,
           "Unmatched ledger lines at the report cutoff. Older statements lack a posting checkpoint.")
    paid=sum(e["data"]["amount"]+e["data"]["recovery"] for e in events if e["kind"]=="Tax remittance" and e["day"]>=start)
    applied=sum(e["data"]["recovery"] for e in events if e["kind"]=="Tax remittance" and e["day"]>=start)
    paid+=sum(l["amount"] for l in window if l["kind"]=="Transfer opening" and l["code"]=="2100")
    applied-=sum(l["amount"] for l in window if l["kind"]=="Transfer opening" and l["code"]=="1300")
    stats = dict(assets=assets,liabilities=liabilities,equity=capital+earnings,revenue=revenue,expense=expense,profit=revenue-expense,
                 cash=cash,ar=total["1100"],ap=-total["2000"],trend=trend,
                 arDifference=total["1100"]-sum(x[7] for x in aging["Invoice"]),
                 apDifference=-total["2000"]-sum(x[7] for x in aging["Bill"]),
                 taxDifference=period["2100"]-paid+sum(x[6] for x in tax),
                 inputDifference=period["1300"]+applied-sum(x[7] for x in tax) if c.info["country"]=="CA" else 0)
    flows_by_type=defaultdict(int)
    categories={"Receipt":"Operating","Payment":"Operating","Expense":"Operating","Payroll":"Operating",
                "Remittance":"Operating","Tax remittance":"Operating","Stock":"Operating","Loan":"Financing",
                "Asset":"Investing","Opening":"Opening entries","Repayment":"Financing","Intercompany":"Review separately"}
    for l in window:
        if l["code"] in bank:
            flows_by_type[categories.get(l["kind"],"Review separately")]+=l["amount"]
    report("Cash flow analysis","Activity|Movement",[[k,v] for k,v in sorted(flows_by_type.items())]+[["Net movement",cash_change]],
           "Management groups by source. Loan payments include interest under financing. Review unclassified flows before use.")
    future=defaultdict(lambda:[0,0])
    for e in documents:
        if e["balance"]:
            key=max(e["data"]["due"],end)[:7]
            future[key][int(e["kind"]=="Bill")]+=e["balance"]
    forecast=[]
    running=cash
    for month,(incoming,outgoing) in sorted(future.items()):
        forecast.append([month,running,incoming,outgoing,running+incoming-outgoing])
        running+=incoming-outgoing
    report("Cash forecast","Month|Opening|Receipts|Payments|Closing",forecast,
           "Assumes open invoices and bills settle at carrying value on due dates. Overdue amounts fall in the cutoff month.")
    from .operations import operating_reports
    operating_reports(report,c,events,window,start,end,stats)
    from .detail import schedules
    money=set(MONEY)|{"Credited"}
    schedules(report,events,children,documents,lines,start,end,money)
    return dict(stats=stats,reports=reports,documents=documents,moneyColumns=sorted(money))
