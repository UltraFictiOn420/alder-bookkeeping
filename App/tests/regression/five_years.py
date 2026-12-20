"""Five simulated year-ends per book, no network or external services. Expected values in cents."""
from calendar import monthrange
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import sys
import secrets

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from alder.core import init, db_open, Book
from alder.closing import readiness
from alder.service import command, trial
from alder.reports import projections
from run import verify


def value(n):
    return ("-" if n<0 else "")+f"{abs(n)//100}.{abs(n)%100:02d}"


def exercise(country,region,currency,framework,tax_type):
    records=[]
    with TemporaryDirectory() as folder:
        path=Path(folder)/"years.sqlite3"
        init(path)
        book=0
        def send(action,**p):
            return command(db,1,dict(p,action=action,book=book,request=secrets.token_hex(12))).get("event")
        with closing(db_open(path)) as db:
            db.execute("INSERT INTO users(name,password) VALUES('example','disabled')")
            book=command(db,1,dict(action="create",name="Five Year "+currency,currency=currency,region=region,
                country=country,fiscal="1",structure="Corporation",framework=framework,request=secrets.token_hex(12)))["book"]
            client=send("contact",kind="Customer",name="Sample studio")
            supplier=send("contact",kind="Supplier",name="Sample stationery")
            rule=send("rule",name="Fictional arithmetic only",version="1",scope="Test sales",
                      day="2021-01-01",verified="2021-01-01",region=region,source="https://example.invalid/training",
                      components=[dict(type=tax_type,rate="5")])
            send("approve",id=rule,confirm="APPROVE")
        cash=payable=receivable=tax=retained=ytd=0
        pending=[]
        for i in range(60):
            year,month=2021+i//12,1+i%12
            key=f"{year}-{month:02d}"
            first=key+"-01"
            end=key+f"-{monthrange(year,month)[1]:02d}"
            # Independent arithmetic, including half-cent cases. No app rounding helpers.
            revenue=10001+i*137
            charge=(revenue*5+50)//100
            cost=1703+i*11
            gross=revenue+charge
            received=gross//2
            paid=cost//2
            cash+=receivable-payable+received-paid
            receivable=gross-received
            payable=cost-paid
            tax+=charge
            profit=revenue-cost
            ytd+=profit
            with closing(db_open(path)) as db:
                common=dict(day=first,due=end,memo="Example",evidence="Invented figures")
                inv=send("issue",**common,kind="Invoice",code="4100",ref="INV"+key,contact=client,
                         amount=value(revenue),tax=str(rule))
                bill=send("issue",**common,kind="Bill",code="5100",ref="BILL"+key,contact=supplier,
                          amount=value(cost),tax="Outside scope" if country=="CA" else "Exempt")
                moves=pending+[(inv,received),(bill,-paid)]
                pending=[(inv,receivable),(bill,-payable)]
                lines=[]
                body="date,description,amount,reference\n"
                for j,(doc,amount) in enumerate(moves):
                    ref=key+"-"+str(j)
                    ev=send("settle",id=doc,day=end,bank="1000",ref=ref,amount=value(abs(amount)))
                    line=db.execute("SELECT l.id FROM lines l JOIN events e ON e.journal=l.journal WHERE e.id=? AND l.code='1000'",(ev,)).fetchone()[0]
                    lines.append(line)
                    body+=f"{end},Example {ref},{value(amount)},{ref}\n"
                send("import",bank="1000",csv=body)
                rows=[e for e in Book(db,1,book).events("Bank row") if e["day"]==end]
                assert len(rows)==len(lines)
                send("reconcile",bank="1000",day=end,ending=value(cash),pairs=[dict(line=l,row=r["id"]) for l,r in zip(lines,rows)])
                mode="yearclose" if month==12 else "lock"
                review=readiness(Book(db,1,book),end,mode)
                assert not review["blocked"],(key,review["priorYear"])
                send(mode,day=end,reviewKey=review["reviewKey"],lastJournal=review["lastJournal"],
                     confirm="CLOSE" if month==12 else "LOCK")
            if month==12:
                retained+=ytd
                ytd=0
            init(path)
            with closing(db_open(path)) as db:
                verify(db)
                c=Book(db,1,book)
                assert c.info["locked"]==end
                report=projections(c,first,end)
                stats=report["stats"]
                t=trial(c)
                expected=[cash,profit,receivable,payable,tax,retained]
                actual=[stats["cash"],stats["profit"],stats["ar"],stats["ap"],-t["2100"],-t["3100"]]
                assert actual==expected,(key,actual,expected)
                for kind,total in (("Bill",payable),("Invoice",receivable)):
                    assert sum(d["open"] for d in report["documents"] if d["kind"]==kind)==total
                assert stats["assets"]==stats["liabilities"]+stats["equity"]
                assert c.events("Reconciliation")[-1]["data"]["ending"]==cash
                assert len(c.events("Year close"))==(i+1)//12
                records.append([currency,end,*expected,*actual])
            if month==12:print("PASS",currency,year,"12 months reopened / retained",value(retained),flush=True)
    return records


if __name__=="__main__":
    cases=exercise("CA","AB","CAD","ASPE","GST")+exercise("US","WA","USD","US GAAP","State")
    if len(sys.argv)>1:
        with open(sys.argv[1],"w",newline="",encoding="utf8") as f:
            writer=csv.writer(f)
            writer.writerow(["currency","month_end"]+[k+"_"+name+"_cents" for k in ("expected","observed") for name in
                ("cash","net_income","receivables","payables","fictional_tax","retained")])
            writer.writerows(cases)
    print("PASS",len(cases),"monthly comparisons after close and reopen. Fictional rates only.")

