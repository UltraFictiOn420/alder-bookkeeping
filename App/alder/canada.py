"""T4127 Option 1. Inputs and stored outputs are cents. Decimal intermediates in dollars.
Regular cash employment, common full-year CPP/EI or whole-year exemptions. No Quebec tax.
"""
from datetime import date
from decimal import Decimal as D, ROUND_DOWN, ROUND_HALF_UP
from .core import day, money, field, number, require, choice, decimal_text

CENT=D("0.01")


def rnd(n):
    return D(n).quantize(CENT,rounding=ROUND_HALF_UP)


def cents(n):
    return int(rnd(n)*100)


def amt(n):
    return D(n)/100


def amount(p,k):
    return money(p.get(k) or "0",zero=True)


def income(schedule,a):
    threshold,bps,constant=next(row for row in reversed(schedule) if a>=row[0])
    return a*bps/10000-constant


def basic(a,low,high,top,floor):
    return rnd(max(D(floor),min(D(top),D(top)-(a-low)*(top-floor)/(high-low))))


def ontario_health(a):
    for floor,base,rate,cap in [(200000,750,25,900),(72000,600,25,750),(48000,450,25,600),(36000,300,6,450),(20000,0,6,300)]:
        if a>floor:
            return min(D(cap),base+(a-floor)*rate/100)
    return D(0)


def regular(t,region,periods,gross,setup,ytd,benefit=0):
    """Compute regular-period withholding, return a reproducible breakdown and credit bases."""
    require(region!="QC" and region in t["tax"],"Use verified manual amounts for Quebec or a jurisdiction outside these tables.")
    require(periods in (12,24,26,27,52,53),"Check the number of pay periods.")
    ympe,yampe,basic_exemption,combined,base,cpp_max,base_max,second_max=t["cpp"]
    ins_max,ei_rate,ei_max,firm_max=t["ei"]
    taxable=amt(gross+benefit)
    pi=D(0) if setup["cppExempt"] else taxable
    ie=D(0) if setup["eiExempt"] else amt(gross)
    exemption=(D(basic_exemption)/periods).quantize(CENT,rounding=ROUND_DOWN)
    prior=amt(ytd["pensionable"])
    cpp=max(0,min(cpp_max-ytd["cpp"],cents((pi-exemption)*combined/10000)))
    cpp2=max(0,min(second_max-ytd["cpp2"],cents((pi+prior-max(prior,D(ympe)))*D("0.04"))))
    ei=max(0,min(ei_max-ytd["ei"],cents(ie*ei_rate/10000)))
    employer_ei=max(0,min(firm_max-ytd["firmEI"],cents(amt(ei)*D("1.4"))))
    f5=rnd(amt(cpp)*(combined-base)/combined)+amt(cpp2)
    annual=periods*taxable
    a=max(D(0),annual-periods*f5)
    annual_cpp=amt(base_max) if cpp+ytd["cpp"]>=cpp_max else min(amt(base_max),max(amt(cpp)*periods*base/combined,amt(ytd["cpp"])))
    annual_ei=amt(ei_max) if ei+ytd["ei"]>=ei_max else min(amt(ei_max),max(amt(ei)*periods,amt(ytd["ei"])))
    credits=annual_cpp+annual_ei
    federal=t["tax"]["CA"]
    provincial=t["tax"][region]
    bpa=basic(a,federal[-2][0],federal[-1][0],*t["federal"])
    province_bpa=bpa if region=="YT" else basic(a,200000,400000,15780,0) if region=="MB" else D(t["amounts"][region])
    tc=bpa if setup["federalClaim"] is None else amt(setup["federalClaim"])
    tcp=province_bpa if setup["regionClaim"] is None else amt(setup["regionClaim"])
    employment=min(annual,D(t["cea"]))
    fed=max(D(0),income(federal,a)-(tc+credits+employment)*federal[0][1]/10000)
    provincial_credits=(tcp+credits)*provincial[0][1]/10000
    t4=income(provincial,a)-provincial_credits
    if region=="AB":
        t4-=max(D(0),provincial_credits-D(provincial[1][0])*D("0.08"))/4
    if region=="YT":
        t4-=employment*D("0.064")
    t4=max(D(0),t4)
    prov=t4
    if region=="BC":
        limit,ceiling=t["bc"]
        if a<=ceiling:
            prov=max(D(0),t4-max(0,D(limit)-max(0,a-25570)*D("0.0356")))
    if region=="ON":
        minimum,child,lo,hi=t["ontario"]
        s=minimum+child*setup["onDependants"]
        surtax=max(0,t4-lo)*D("0.20")+max(0,t4-hi)*D("0.36")
        subtotal=t4+surtax
        prov=subtotal-min(subtotal,max(0,2*s-subtotal))+ontario_health(a)
    # T4127 rounds combined tax once. Allocate any residual cent to the province.
    total=cents((fed+prov)/periods)+setup["additionalTax"]
    federal_t=cents(D(fed)/periods)+setup["additionalTax"]
    employee=dict(CPP=cpp,CPP2=cpp2,EI=ei,Federal=federal_t,Provincial=total-federal_t)
    employer=dict(CPP=cpp,CPP2=cpp2,EI=employer_ei)
    return employee,employer,dict(annualTaxable=cents(a),cppExemption=cents(exemption) if pi else 0,enhancedCPP=cents(f5),
        federalClaim=cents(tc),regionClaim=cents(tcp),additionalTax=setup["additionalTax"],pensionable=cents(pi),
        insurable=cents(ie),benefit=benefit,periods=periods,prior=ytd,edition=t["edition"],effective=t["day"],through=t["until"])


def eligible(c):
    require(c.info["country"]=="CA" and c.info["currency"]=="CAD","Automatic Canadian payroll requires a Canadian company with CAD as its ledger currency.")


def setup(c,p):
    from .staff import employee,CYCLE
    from .rates import select
    eligible(c)
    ident=number(p.get("id"))
    person=employee(c,ident)["data"]
    when=day(p.get("day"))
    require(when>c.info["locked"],"The effective date is locked.")
    t,_,_=select(c.events(),when)
    require(person["region"] in t["amounts"] or person["region"] in ("MB","YT"),"Quebec source deductions need separate provincial rules. Use verified manual amounts.")
    require(p.get("checked")=="yes","Review the employee's TD1 claims, exemptions and earlier pay before saving.")
    n=number(p.get("periods"))
    normal=CYCLE[person["cycle"]]
    require(n==normal or normal in (26,52) and n==normal+1,"Select the actual number of periods for this employee's pay frequency.")
    ytd={k:amount(p,k) for k in ("pensionable","insurable","cpp","cpp2","ei","firmEI")}
    require(ytd["cpp"]<=t["cpp"][5] and ytd["cpp2"]<=t["cpp"][-1] and ytd["ei"]<=t["ei"][2] and ytd["firmEI"]<=t["ei"][3],"Opening payroll contributions exceed the annual maximum.")
    require(not ytd["cpp2"] or ytd["pensionable"]>t["cpp"][0]*100,"Check CPP2 against pensionable earnings.")
    require(not ytd["cpp"] or ytd["pensionable"],"Add earlier pensionable earnings.")
    require(not ytd["ei"] or ytd["insurable"],"Add earlier insurable earnings.")
    require(when[5:]!="01-01" or not any(ytd.values()),"January 1 starts a new calendar year with zero payroll balances.")
    dep=p.get("onDependants") or "0"
    require(dep=="0" or person["region"]=="ON","Only use Ontario dependants for Ontario employees.")
    settings=dict(periods=n,region=person["region"],cycle=person["cycle"],ytd=ytd,onDependants=0 if dep=="0" else number(dep,99),
           additionalTax=amount(p,"additionalTax"),cppExempt=choice(p.get("cppStatus"),["Standard","Exempt"])=="Exempt",
           eiExempt=choice(p.get("eiStatus"),["Standard","Exempt"])=="Exempt",note=field(p,"note",180,True))
    require(not (settings["cppExempt"] and (ytd["cpp"] or ytd["cpp2"]) or settings["eiExempt"] and ytd["ei"]),"Mixed exemption years need manual review.")
    for k in ("federalClaim","regionClaim"):
        settings[k]=amount(p,k) if p.get(k,"")!="" else None
    return c.event("Payroll tax setup",when,settings,parent=ident)


def configuration(events,ident,when):
    choices=[x for x in events if x["kind"]=="Payroll tax setup" and x["parent"]==ident and x["day"][:4]==when[:4] and x["day"]<=when]
    require(choices,"Open the employee's Pay & tax tab and save a Canadian tax setup for this pay date, or choose manual payroll.")
    return max(choices,key=lambda x:(x["day"],x["id"]))


def calculate(c,events,person,when,row,detail,config,cancelled):
    from .rates import select
    eligible(c)
    t,stamp,revision=select(events,when)
    ident=person["id"]
    params=config["data"]
    require(person["region"]==params["region"] and person["cycle"]==params["cycle"],"Review the employee tax setup after changing region or pay frequency.")
    require(not detail["otherPay"] and not detail["adjustment"],"Use manual payroll for bonuses, retroactive amounts, partial periods and signed adjustments.")
    require(not any(v for k,v in detail["employee"].items() if k not in ("Benefits","Other")) and
            not any(v for k,v in detail["employer"].items() if k!="Other"),"Remove manual statutory amounts before using automatic deductions.")
    if person.get("birth") and not params["cppExempt"]:
        age=int(when[:4])-int(person["birth"][:4])
        require(18<age<70,"Verify CPP eligibility and use manual amounts for an age transition or a full-year exemption where applicable.")
    ytd=params["ytd"].copy()
    for event in events:
        if event["kind"]!="Pay detail" or event["parent"]!=ident or event["id"] in cancelled or event["day"][:4]!=when[:4]:
            continue
        require(event["day"]<when,"Process each employee's payroll in pay-date order, once per pay date.")
        if event["day"]<config["day"]:
            require(event["id"]<config["id"],"Earlier pay changed since this opening record. Reconcile opening balances first.")
            continue
        d=event["data"]
        require(d.get("cra") and d["region"]==person["region"],"Previous manual or interprovincial payroll needs a new verified opening record after the last pay date.")
        for k in ("pensionable","insurable"):
            ytd[k]+=d["cra"][k]
        for k in ("cpp","cpp2","ei"):
            ytd[k]+=d["employee"][k.upper()]
        ytd["firmEI"]+=d["employer"]["EI"]
    for x in events:
        if x["kind"]=="Pay cancellation" and x["parent"]==ident and x["id"]>config["id"]:
            voided=next((v for v in events if v["id"]==x["data"]["detail"]),None)
            require(not voided or not (when[:4]==voided["day"][:4] and voided["day"]<config["day"]),"Review the opening record after the payroll reversal.")
    emp,firm,info=regular(t,person["region"],params["periods"],detail["gross"],params,ytd,amount(row,"benefit"))
    detail["employee"].update(emp)
    detail["employer"].update(firm)
    detail["withheld"]=sum(detail["employee"].values())
    detail["net"]=detail["gross"]-detail["withheld"]
    detail["extra"]=sum(detail["employer"].values())
    require(detail["net"]>0,"Calculated deductions use all available cash. Review the employee's pay and tax setup.")
    detail["cra"]=dict(info,fingerprint=stamp,rateVersion=revision,setup=config["id"])

