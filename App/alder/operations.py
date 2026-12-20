"""Operational subledgers and planning inputs. No statutory payroll calculation."""
from decimal import Decimal
from .core import field, money, number, day, rounded, require

DEDUCTIONS = {"CA":["CPP","CPP2","QPP","EI","QPIP","Federal","Provincial","Benefits","Other"],
              "US":["Federal","Social Security","Medicare","Additional Medicare","State","Local","Benefits","Other"]}
EMPLOYER = {"CA":["CPP","CPP2","QPP","EI","QPIP","Other"],"US":["Social Security","Medicare","FUTA","SUTA","Other"]}


def month_index(when):
    return int(when[:4])*12 + int(when[5:7])


def position(events):
    return sum(x["data"]["units"] for x in events),sum(x["data"]["value"] for x in events)


def payroll_parts(p,key,options):
    data = p.get(key,{})
    require(isinstance(data,dict) and set(data)<=set(options),"Check deduction types for this payroll country.")
    result = {k:money(v or "0",zero=True) for k,v in data.items()}
    require(not (result.get("CPP") and result.get("QPP")), "Use separate payroll groups for CPP and QPP.")
    return result


def operate(c,p):
    a = p["action"]
    when = day(p.get("day"))
    name = field(p,"name",100)
    tag = field(p,"tag",60,True)
    bank = c.account(p.get("bank"),controls=["bank"]) if a in ("payroll","receive","asset","borrow","repay") else None
    parent = None
    ref = field(p,"ref",70)
    if a=="payroll":
        country = c.info["country"]
        gross = money(p.get("amount"))
        deductions = payroll_parts(p,"employee",DEDUCTIONS[country])
        employer = payroll_parts(p,"employer",EMPLOYER[country])
        withheld,extra = sum(deductions.values()),sum(employer.values())
        require(withheld<gross,"Employee deductions must be below gross pay.")
        data = dict(gross=gross,employee=deductions,employer=employer,withheld=withheld,extra=extra,net=gross-withheld)
        kind = "Payroll"
        lines = [("5500",gross),("5510",extra),("2200",-withheld-extra),(bank,withheld-gross)]
    elif a=="remit":
        amount = money(p.get("amount"))
        bank = c.account(p.get("bank"),controls=["bank"])
        last = c.db.execute("""SELECT max(j.day),coalesce(sum(l.amount),0) FROM lines l JOIN journals j ON l.journal=j.id
                               WHERE l.book=? AND l.code='2200' AND j.sealed=1""",(c.id,)).fetchone()
        require(last[0] and when>=last[0] and amount<=-last[1],"Check payroll dates and unpaid liabilities.")
        kind,data,lines="Remittance",dict(amount=amount),[("2200",amount),(bank,-amount)]
    elif a in ("receive","consume"):
        sku = field(p,"sku",30).upper()
        qty = number(p.get("units"),1_000_000)
        prior = [x for x in c.events("Stock") if x["data"]["sku"]==sku]
        require(not prior or when>=prior[-1]["day"],"Stock movements must follow the last movement for that item.")
        onhand,value = position(prior)
        kind = "Stock"
        if a=="receive":
            cost = money(p.get("amount"))
            lines = [("1200",cost),(bank,-cost)]
        else:
            require(qty<=onhand,"Insufficient stock. Check quantities and transaction order.")
            cost = -(value if qty==onhand else rounded(Decimal(value)*qty/onhand))
            require(cost and (qty==onhand or -cost<value),"Use a larger cost per unit to avoid a rounding residual.")
            qty = -qty
            lines = [("1200",cost),("5000",-cost)]
        data = dict(sku=sku,units=qty,value=cost)
    elif a=="asset":
        cost = money(p.get("amount"))
        residual = money(p.get("residual","0"),zero=True)
        months = number(p.get("months"),600)
        require(cost-residual>=months,"Allow at least one cent of depreciation per month.")
        data = dict(cost=cost,residual=residual,months=months)
        kind, lines = "Asset",[("1500",cost),(bank,-cost)]
    elif a=="depreciate":
        asset = c.get(p.get("id"),"Asset")
        parent = asset["id"]
        d = asset["data"]
        prior = c.events("Depreciation",parent)
        index = len(prior)+1
        require(index<=d["months"],"This asset has reached its residual value.")
        require(when>=asset["day"] and month_index(when)==month_index(asset["day"])+index-1,
                "Post the next uncharged month, starting in the acquisition month.")
        amount = rounded(Decimal(d["cost"]-d["residual"])*index/d["months"])-sum(x["data"]["charge"] for x in prior)
        data = dict(charge=amount,month=index,asset=asset["ref"])
        kind,lines = "Depreciation",[("5600",amount),("1590",-amount)]
    elif a=="borrow":
        principal = money(p.get("amount"))
        data = dict(principal=principal,interest=0)
        kind,lines = "Loan",[(bank,principal),("2300",-principal)]
    elif a=="repay":
        loan = c.get(p.get("id"),"Loan")
        parent = loan["id"]
        principal = money(p.get("amount"),zero=True)
        interest = money(p.get("interest","0"),zero=True)
        prior = c.events("Repayment",parent)
        require(when>=(prior[-1]["day"] if prior else loan["day"]),"Check the date against earlier loan activity.")
        require(principal<=loan["data"]["principal"]+sum(x["data"]["principal"] for x in prior),"Principal exceeds the loan balance.")
        data = dict(principal=-principal,interest=interest,loan=loan["ref"])
        kind,lines = "Repayment",[("2300",principal),("5700",interest),(bank,-principal-interest)]
    elif a=="budget":
        code = c.account(p.get("code"),["Revenue","Expense"])
        require(when.endswith("-01"),"Enter the first day of the budget month.")
        return {"event":c.event("Budget",when,dict(name=name,tag=tag,code=code,amount=money(p.get("amount"),zero=True)),ref=ref)}
    else:
        raise ValueError("Unknown activity")
    j = c.post(when,ref+" · "+name,kind,[l for l in lines if l[1]],tag)
    return {"event":c.event(kind,when,dict(data,name=name,tag=tag),ref,j,parent)}


def operating_reports(report,c,events,window,start,end,stats):
    stock,assets,loans,schedule,payroll,plans,charges = {},{},{},[],[],{},[]
    for e in events:
        d,k,ref = e["data"],e["kind"],e["ref"]
        if k=="Stock":
            item = stock.setdefault(d["sku"],[0,0])
            item[0]+=d["units"]
            item[1]+=d["value"]
        elif k=="Asset":
            assets[e["id"]]=[ref,d["name"],e["day"],d["cost"],d["residual"],d["months"],0,d["cost"]]
        elif k=="Depreciation":
            asset = assets[e["parent"]]
            asset[6]+=d["charge"]
            asset[7]-=d["charge"]
            if e["day"]>=start:
                schedule.append([d["asset"],e["day"],d["month"],d["charge"],asset[7],e["journal"]])
        elif k=="Payroll" and e["day"]>=start:
            payroll.append([e["day"],ref,d["name"],d["gross"],d["withheld"],d["extra"],d["net"],e["journal"]])
            for side in ("employee","employer"):
                for label,v in d[side].items():
                    if v:
                        charges.append([e["day"],ref,side,label,v,e["journal"]])
        elif k=="Loan":
            loans[e["id"]]=[ref,d["name"],e["day"],d["principal"],0,d["principal"]]
        elif k=="Repayment":
            loans[e["parent"]][-2]+=d["interest"]
            loans[e["parent"]][-1]+=d["principal"]
        elif k=="Budget" and e["day"]>=start:
            plans[(d["name"],e["day"][:7],d["code"],d["tag"])]=d["amount"]
    variances=[]
    for (scenario,month,code,tag),v in plans.items():
        sign = 1 if c.accounts[code]["kind"]=="Expense" else -1
        actual=sum(l["amount"]*sign for l in window if l["kind"]!="Closing" and l["code"]==code and l["day"][:7]==month and (not tag or l["tag"]==tag))
        variances.append([scenario,month,code,tag,v,actual,actual-v])
    report("Budget vs actual","Scenario|Month|Account|Dimension|Budget|Actual|Variance",variances,
           "Latest target per scenario, month, account and dimension. Variance is actual less budget. Select whole months.")
    report("Inventory valuation","SKU|Units|Value",[[sku,*values] for sku,values in stock.items()],"Perpetual moving-average cost through the cutoff.")
    report("Fixed asset register","Asset|Description|Date|Cost|Residual|Months|Depreciation|Book value",list(assets.values()))
    report("Depreciation","Asset|Date|Month|Depreciation|Book value|Journal",schedule,"Straight-line book charges only.")
    report("Loan balances","Loan|Description|Date|Principal|Interest|Outstanding",list(loans.values()))
    report("Payroll register","Date|Reference|Group|Gross|Deductions|Employer|Net|Journal",payroll)
    report("Payroll components","Date|Reference|Side|Component|Amount|Journal",charges,"Amounts supplied by the preparer. No withholding calculation.")

