"""Private fictional books and recorded formative assessments."""
from datetime import date,timedelta
from .core import choice, require, new_book, number
from .trade import trade,issue,settle

SCENARIOS = {"Studio":("Juniper Design Co.","CA","AB","CAD","ASPE","Brand identity"),
             "Retail":("Fjord Paper Goods","US","OR","USD","US GAAP","Stationery order"),
             "Consulting":("Linden Advisory","CA","ON","CAD","ASPE","Process review"),
             "Construction":("Cedar Ridge Builders","US","WA","USD","US GAAP","Renovation milestone"),
             "Restaurant":("Rue des Pins Café","CA","QC","CAD","ASPE","Catering"),
             "E-commerce":("Field Supply Online","US","CO","USD","US GAAP","Online order"),
             "Manufacturing":("Tamarack Fabrication","CA","BC","CAD","ASPE","Custom assembly"),
             "Rental":("Northline Rentals","US","MN","USD","US GAAP","Monthly rental"),
             "Professional":("Spruce Surveying","CA","SK","CAD","ASPE","Site survey")}

from . import alberta
SCENARIOS.update({k:(v[0],"CA","AB","CAD","ASPE",v[2]) for k,v in alberta.FIRMS.items()})

LESSONS = [
("Account classes","A client owes you 600 for completed work. Which class contains the receivable?",
 ["Revenue","Asset","Liability"],1,"A receivable is a right to collect cash. Debit the asset and credit earned revenue. The balance sheet and income statement both change."),
("Opening capital","The owner deposits 3,000 as capital. Which entry records the deposit?",
 ["Debit bank, credit equity","Debit bank, credit sales","Debit equity, credit bank"],0,"The contribution raises both cash and equity. Treating it as a sale overstates revenue and profit."),
("Double entry","A bank statement shows a 12 fee. Which side increases bank-fee expense?",
 ["Credit","Debit","Neither"],1,"Debit bank fees and credit bank by 12. Cash and net income both fall by 12."),
("Customer receipt","An invoice for 900 is posted. The customer pays 350. What is still receivable?",
 ["350","900","550"],2,"Debit bank and credit accounts receivable 350. Recording more revenue would duplicate the sale. The remaining asset is 550."),
("Supplier bill","You receive an unpaid office-supplies bill for 85, consumed today. Ignore tax.",
 ["Debit supplies expense, credit payables","Debit payables, credit bank","Debit bank, credit sales"],0,"A bill increases expense and the liability. Only the later payment debits payables and credits the bank."),
("Trial balance","Debits exceed credits by 20. Can this journal post?",
 ["Yes, if bank is positive","No","Yes, if tax is zero"],1,"Every entry must balance. Inspect both sides and the source document. Never add unsupported income just to force equality."),
("Bank reconciliation","The statement closes at 1,000. A recorded payment of 90 has not cleared. With no other differences, what is the ledger balance?",
 ["1,090","1,000","910"],2,"The outstanding payment has already reduced bank in the ledger. Subtract 90 from the statement. Posting it twice understates cash."),
("Sales tax","For this exercise only, tax is 5% on an exclusive price of 200. How much is revenue?",
 ["200","210","190"],0,"Debit receivables 210, credit revenue 200 and credit tax payable 10. The tax belongs to the authority."),
("Payroll","Approved gross pay is 800. Employees have 130 withheld. Employer contributions are 45. What is net pay?",
 ["625","670","715"],1,"Employees receive 670. Debit wages 800 and employer cost 45, credit cash 670 and payroll liabilities 175."),
("Inventory","Buy two units at 10 each and two at 20 each. Under moving average, what is the cost of one unit sold?",
 ["10","20","15"],2,"Cost 60 divided by four units is 15. Debit cost of goods sold and credit inventory 15. Three units remain at 45."),
("Equipment","A machine costs 1,300 with a residual value of 100 over 12 months. What is the monthly straight-line book charge?",
 ["100","108.33","1,200"],0,"Allocate the 1,200 depreciable base over 12 months. Debit expense and credit accumulated depreciation. Tax schedules are separate."),
("Accruals","A 400 service was consumed in December and is payable in January. When is the expense recognised on accrual books?",
 ["January","December","When the owner decides"],1,"Debit expense and credit an accrued liability in December. Clear or reverse the accrual when recording the invoice so it is not counted twice."),
("Financial statements","Assets are 18,000 and liabilities are 7,500. What is total equity?",
 ["25,500","7,500","10,500"],2,"Equity is the residual interest. Check that liabilities plus equity equal total assets and reconcile unclosed earnings."),
("Year-end review","The receivables control exceeds your open invoice list by 100. What is the next step?",
 ["Investigate dates, allocations and manual entries","Lock immediately","Write off 100"],0,"Trace both records at the same cutoff, find the unsupported movement and correct it with evidence. An unexplained write-off changes earnings.")]


def lessons(c,events):
    attempts = [x["data"] for x in events if x["kind"]=="Attempt" and x["actor"]==c.user]
    return [dict(id=i,title=t,question=q,choices=options,level="Foundations" if i<=5 else "Applied" if i<=10 else "Review",
                 passed=any(a["id"]==i and a["correct"] for a in attempts),
                 tries=sum(a["id"]==i for a in attempts)) for i,(t,q,options,_,__) in enumerate(LESSONS,1)]


def answer(c,p):
    require(c.info["practice"],"Choose a practice company first.")
    ident=number(p.get("id"),len(LESSONS))
    selected=number(p.get("answer"),3)-1
    title,question,options,correct,reason=LESSONS[ident-1]
    result = dict(id=ident,correct=selected==correct,selected=options[selected],solution=options[correct],reason=reason)
    c.event("Attempt",date.today().isoformat(),result)
    return result


def practice(db,uid,p,c=None):
    today = date.today()
    if c is not None:
        c.allow("Owner")
        require(c.info["practice"] and p.get("confirm")=="RESET","Only a practice book can be reset. Type RESET to confirm.")
        scenario=c.info["config"]["classification"]
        c.audit("Archived practice",scenario)
        db.execute("UPDATE books SET archived=1 WHERE id=?",(c.id,))
    else:
        scenario=choice(p.get("scenario","Studio"),SCENARIOS,"practice scenario")
    if scenario in alberta.FIRMS:
        return alberta.begin(db,uid,scenario,today)
    name,country,region,currency,framework,work = SCENARIOS[scenario]
    ctx=new_book(db,uid,dict(name=name,country=country,region=region,currency=currency,framework=framework,
                 structure="Corporation",fiscal="1",classification=scenario),True)
    def when(days):
        return (today-timedelta(days=days)).isoformat()
    ctx.post(when(166),"Opening capital · founder deposit","Opening",[("1000",1200000),("3000",-1200000)])
    parties=[]
    for i,n in enumerate(["Harbour House","Fable Coffee","Slate & Pine","Westward Studio","Elmfield Group",
                          "Moss Printworks","Station Supply","Willow Properties"]):
        parties.append(trade(ctx,dict(action="contact",kind="Customer" if i<5 else "Supplier",name=n,
                       email="office@"+str(i)+".example"))["event"])
    base=dict(day=when(0),currency=currency,tax="Outside scope",evidence="Fictional scenario excludes tax for the exercise.")
    for i,(ago,price,paid) in enumerate([(161,3200,3200),(130,4900,4900),(104,4100,4100),(85,6500,6500),
                                        (60,5800,5800),(44,7300,7300),(31,3800,1900),(18,4250,0),(7,2600,600),(2,1850,0)]):
        e=issue(ctx,dict(base,kind="Invoice",ref=f"INV-{1041+i}",memo=work,day=when(ago),due=when(ago-21),
                    amount=str(price),contact=parties[i%5],code="4000" if scenario in ("Retail","E-commerce") else "4100",tag="Main"))
        if paid:
            settle(ctx,dict(action="settle",id=e,day=when(max(ago-5,0)),amount=str(paid),bank="1000",ref=f"REC-{301+i}"))
    for i,ago in enumerate([150,120,90,60,30,4]):
        issue(ctx,dict(base,kind="Expense",ref=f"RENT-{i+1}",memo="Studio rent",day=when(ago),amount="1250",
                       contact=parties[7],bank="1000",code="5200",tag="Main"))
    for i,(ago,amount) in enumerate([(144,455),(110,1320),(68,970),(33,1570),(14,810),(3,640)]):
        e=issue(ctx,dict(base,kind="Bill",ref=f"B-{813+i}",memo="Production services" if i%2==0 else "Supplies",
                     day=when(ago),due=when(ago-14),amount=str(amount),contact=parties[5+i%2],
                     code="5300" if i%2==0 else "5100",tag="Main"))
        if i<4:
            settle(ctx,dict(action="settle",id=e,day=when(ago-6),amount=str(amount),bank="1000",ref=f"PAY-{210+i}"))
    for name,offset in [("Review overdue invoices",0),("Match the bank statement",2),("Check supplier bills",4)]:
        ctx.event("Task",when(-offset),dict(name=name,owner=""))
    from .staff import create_or_update, record
    for n,first,last,job,department,basis,rate in [(1,"Jamie","Chen","Coordinator","Operations","Hourly","24.50"),
                                                  (2,"Morgan","Roy","Team lead","Sales","Salary","62400")]:
        ident=create_or_update(ctx,dict(first=first,last=last,job=job,department=department,code=f"EMP-{n:03}",
           status="Active",category="Full-time",hire=when(150),region=region,rate=rate,otRate="40",basis=basis,
           cycle="Biweekly",method="Direct deposit",standard="40",vacationCredit="3",sickCredit="1",
           openingVacation="24",openingSick="8",email=first.lower()+"@example.com",costCentre=department,
           location="Main office",notes="Fictional practice employee",provider="Demo register",federalForm=when(150)))
        if n==1:
            t=record(ctx,dict(action="hours",id=ident,day=when(2),regular="7.50",overtime="1",tag="Main"))
            record(ctx,dict(action="timeDecision",id=t,decision="Approved",note="Sample time"))
            record(ctx,dict(action="hours",id=ident,day=when(1),regular="8",tag="Main"))
    return {"book":ctx.id}
