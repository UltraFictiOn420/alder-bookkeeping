"""Regression tests from the 0.3.0 review. All ledgers are disposable."""
from .test_kernel import Case, BASE, OPEN
from .test_staff import PERSON, PERIOD, DATES
from alder.core import Book, Problem
from alder.workflow import snapshot
from alder.service import ledger
from alder.banking import preview
from alder.payterms import normal

HEADER="date,description,amount,reference\n"


class Release(Case):
    def person(self,**changes):
        return self.do("employee",**dict(PERSON,**changes))["event"]

    def approved(self,emp,day,**values):
        hr=self.do("hours",id=emp,day=day,**values)["event"]
        self.do("timeDecision",id=hr,decision="Approved")

    def test_split_hourly_overtime_leave(self):
        emp=self.person()
        self.approved(emp,"2025-03-02",regular="4",overtime="1",vacation="1")
        self.approved(emp,"2025-03-10",regular="4",overtime="1",sick="1")
        version=self.person(id=emp,version=emp,rate="25",otRate="40",effectiveFrom="2025-03-10",change="Increase")
        self.do("payRun",staff=[dict(id=emp,version=version)],**PERIOD)
        d=self.c.events("Pay detail")[0]["data"]
        self.assertEqual([x["base"] for x in d["rateSegments"]],[8000,10000])
        self.assertEqual([d[k] for k in ("base","otPay","leavePay","gross")],[18000,7000,4500,29500])
        self.assertRaises(Problem,self.person,id=emp,version=version,rate="26",effectiveFrom="2025-03-14",change="Late")
        self.assertRaises(Problem,self.person,id=emp,version=version,rate="26",change="No date")

    def test_frequency_change_requires_split(self):
        emp=self.person()
        rev=self.person(id=emp,version=emp,cycle="Weekly",effectiveFrom="2025-03-05",change="Change")
        self.assertRaisesRegex(Problem,"frequency",self.do,"payRun",staff=[dict(id=emp,version=rev)],**PERIOD)
        self.assertEqual(ledger(self.c),[])

    def test_calendar_boundaries(self):
        for n,a,b in [("Monthly","2024-02-01","2024-02-29"),("Weekly","2024-12-30","2025-01-05"),
                      ("Biweekly","2025-01-27","2025-02-09"),("Twice monthly","2025-02-16","2025-02-28"),
                      ("Twice monthly","2025-03-01","2025-03-15")]:
            self.assertTrue(normal(n,a,b))
            self.assertFalse(normal(n,a,a))
        self.assertFalse(normal("Monthly","2024-02-01","2024-02-28"))

    def test_partial_salary_adjust(self):
        emp=self.person(basis="Salary",rate="52000")
        data=dict(PERIOD,end=PERIOD["start"])
        row=dict(id=emp,version=emp,periodChoice="adjust")
        for change in [dict(),dict(note="Missing amount"),dict(adjustment="-1800"),dict(periodChoice="full",note="Mismatch",adjustment="-1800")]:
            self.assertRaises(Problem,self.do,"payRun",staff=[dict(row,**change)],**data)
        self.do("payRun",staff=[dict(row,note="Reviewed single day",adjustment="-1800")],**data)
        self.check("5500",20000)

    def test_change_in_salary_mid_period(self):
        emp=self.person(basis="Salary",rate="52000")
        rev=self.person(id=emp,version=emp,rate="78000",basis="Salary",effectiveFrom="2025-03-08",change="Raise")
        row=dict(id=emp,version=rev,periodChoice="full",note="Reviewed")
        self.assertRaisesRegex(Problem,"mid-period",self.do,"payRun",staff=[row],**PERIOD)
        self.do("payRun",staff=[dict(row,periodChoice="adjust",adjustment="500")],**PERIOD)
        self.check("5500",250000)

    def test_full_salary_approval(self):
        emp=self.person(basis="Salary",rate="52000")
        row=dict(id=emp,version=emp,periodChoice="full",note="Approved full payment")
        self.do("payRun",staff=[row],**dict(PERIOD,end="2025-03-10"))
        self.check("5500",200000)

    def clearing(self,second):
        ids=[self.person(code="C"+str(i),basis="Salary",rate=str(x*26),method="Cheque") for i,x in enumerate([1000,second])]
        self.do("payRun",staff=[dict(id=i,version=i) for i in ids],**PERIOD)
        before=ledger(self.c)
        state=lambda: snapshot(self.c,DATES)["cheques"]
        sources=[x["source"] for x in state()["ready"]]
        self.do("issueCheques",bank="1000",ids=sources,serial="600",verified="yes")
        register=state()["register"]
        self.assertEqual([r["serial"] for r in register],[600,601])
        self.assertEqual(len(set(r["bankLine"] for r in register)),2)
        self.check("1000",-100*(1000+second))
        self.do("member",name="reader",role="Bookkeeper")
        self.assertFalse(snapshot(Book(self.db,2,self.book),DATES)["cheques"]["register"])
        for n,(amount,end) in enumerate([(1000,"2025-03-31"),(second,"2025-04-30")]):
            self.do("import",bank="1000",csv=HEADER+f"{end},Paper,-{amount},{600+n}")
            row=next(x for x in self.c.events("Bank row") if x["day"]==end)
            self.do("reconcile",day=end,ending=str(-1000-second*n),bank="1000",pairs=[dict(row=row["id"],line=register[n]["bankLine"])])
            self.assertEqual([x["cleared"] for x in state()["register"]],[True,bool(n)])
        march=snapshot(self.c,dict(DATES,end="2025-03-31"))["reports"]["Cheque register"]["rows"]
        self.assertEqual([x[8] for x in march],["Yes","No"])
        self.assertEqual(ledger(self.c),before)

    def test_individual_cheques(self):
        self.clearing(1500)

    def test_identical_amount_cheques(self):
        self.clearing(1000)

    def test_maximum_cheque_payroll_and_reversal(self):
        people=[self.person(code="P"+str(i),basis="Salary",rate="26000",method="Cheque") for i in range(40)]
        staff=[dict(id=i,version=i,employee={"CPP":"1"},employer={"CPP":"1"}) for i in people]
        run=self.do("payRun",staff=staff,**PERIOD)["event"]
        self.assertEqual(len(ledger(self.c)),121)
        self.check("1000",-3996000)
        self.do("cancelRun",id=run,day="2025-03-19",ref="Reverse",reason="Test")
        self.check("1000",0)

    def test_fiscal_lock_not_calendar(self):
        self.book=self.do("create",**dict(BASE,name="April",fiscal="4"))["book"]
        self.do("journal",**dict(OPEN,kind="Journal",lines=[dict(code="1000",debit="12"),dict(code="4100",credit="12")]))
        self.assertRaisesRegex(Problem,"2025-03-31",self.do,"lock",day="2025-04-01",confirm="LOCK")
        self.do("lock",day="2025-03-30",confirm="LOCK")
        self.do("yearclose",day="2025-03-31",confirm="CLOSE")
        self.check("4100",0)
        self.check("3100",-1200)

    def test_reused_references(self):
        def data(n): return dict(bank="1000",csv=HEADER+f"2025-03-01,Paper,-{n},Same")
        self.do("import",**data(10))
        row=preview(self.c,data(20))[0]
        self.assertTrue(row["conflict"])
        self.assertEqual(row["prior"][0]["amount"],-1000)
        self.assertRaises(Problem,self.do,"import",**data(20))
        self.assertEqual(self.do("import",**data(20),decisions={row["review"]:"skip"})["skipped"],1)
        self.assertEqual(self.do("import",**data(20),decisions={row["review"]:"keep"})["added"],1)
        self.assertEqual(self.do("import",**data(20))["added"],0)
        self.assertRaises(Problem,self.do,"import",**data(30),decisions={row["review"]:"keep"})
        self.assertEqual(len(self.c.events("Bank row")),2)

    def test_more_than_500_one_day(self):
        for n in range(501):
            self.do("journal",**dict(OPEN,memo="Deposit "+str(n)))
        lines=[x for x in ledger(self.c) if x["code"]=="1000"]
        for group in (range(500),range(500,501)):
            from alder.banking import preview
            packet=dict(bank="1000",csv=HEADER+"".join(f"2025-03-01,Deposit,1000,R{n}\n" for n in group))
            self.do("import",**packet,decisions={x["review"]:"keep" for x in preview(self.c,packet) if x["conflict"]})
        pairs=[dict(line=x["id"],row=r["id"]) for x,r in zip(lines,self.c.events("Bank row"))]
        self.do("reconcile",bank="1000",pairs=pairs,day="2025-03-31",ending="501000")
        self.assertEqual(len(snapshot(self.c,DATES)["matches"]),501)


    def test_draft_privacy_and_collisions(self):
        self.do("member",name="reader",role="Bookkeeper")
        data=dict(kind="Expense",fields=dict(memo='Private memo',recover="on"),items=[dict(price="12.")])
        a=self.do("saveWork",**data)
        self.assertFalse(snapshot(Book(self.db,2,self.book),DATES)["unfinished"])
        self.assertRaises(Problem,self.do,"discardWork",uid=2,**a)
        self.assertRaises(Problem,self.do,"saveWork",uid=2,**data,**a)
        b=self.do("saveWork",**data,**a)
        self.assertRaises(Problem,self.do,"discardWork",**a)
        self.assertEqual(snapshot(self.c,DATES)["unfinished"][0]["items"][0]["price"],"12.")
        self.assertRaises(Problem,self.do,"saveWork",**dict(data,fields={"password":"forbidden"}))
        self.do("discardWork",**b)
        self.assertFalse(snapshot(self.c,DATES)["unfinished"])
        self.assertEqual(ledger(self.c),[])

    def test_post_draft_exactly_once(self):
        customer=self.do("contact",kind="Customer",name="Pine")["event"]
        key=self.do("saveWork",kind="Invoice",fields=dict(ref="CUSTOM"),items=[dict()])
        invoice=dict(kind="Invoice",contact=customer,day="2025-03-15",due="2025-03-30",ref="CUSTOM",
                     code="4100",amount="9",memo="Sample",tax="Outside scope",evidence="fixture",**key)
        self.assertRaises(Problem,self.do,"issue",**dict(invoice,amount=""))
        self.assertEqual(len(snapshot(self.c,DATES)["unfinished"]),1)
        self.do("issue",**invoice)
        self.assertFalse(snapshot(self.c,DATES)["unfinished"])
        self.assertRaises(Problem,self.do,"issue",**dict(invoice,ref="REPLAY"))
        self.check("1100",900)

