"""0.3.2 tests with isolated books. Verify blocked writes, positive paths and recovery."""
from .test_kernel import Case, OPEN
from .test_staff import PERSON, PERIOD, DATES
from alder.core import Book, Problem, db_open, transaction
from alder.closing import readiness
from alder.service import command, ledger, trial
from alder.workflow import snapshot
import sqlite3, json

MARCH="2025-03-31"
YEAR="2025-12-31"
APRIL="2025-04-30"


class Controls(Case):
    def emp(self,**update):
        return self.do("employee",**dict(PERSON,**update))["event"]

    def time(self,emp,date="2025-03-05",approve=False,**hours):
        row=self.do("hours",id=emp,day=date,**(hours or {"regular":"8"}))["event"]
        if approve:
            self.do("timeDecision",id=row,decision="Approved")
        return row

    def cash(self,amount=100,code="4100"):
        j=self.do("journal",kind="Journal",day="2025-03-02",memo="Test sale",lines=[
              dict(code="1000",debit=str(amount)),dict(code=code,credit=str(amount))])["journal"]
        return self.db.execute("SELECT id FROM lines WHERE journal=? AND code='1000'",(j,)).fetchone()[0]

    def bankrow(self,ref="A",amount=100,date="2025-03-25"):
        self.do("import",bank="1000",csv="date,description,amount,reference\n"+date+",Deposit,"+str(amount)+","+ref)
        return next(x["id"] for x in self.c.events("Bank row") if x["ref"]=="1000/"+ref)

    def match(self,r,l,end=MARCH,ending="100",action="reconcile",**extra):
        return self.do(action,bank="1000",day=end,ending=ending,pairs=[dict(row=r,line=l)],**extra)

    def pay(self,i,**params):
        return self.do("payRun",staff=[dict(id=i,version=i)],**dict(PERIOD,**params))["event"]

    def legacy_lock(self,cutoff=MARCH):
        # A separate upgrade test creates this situation using an actual old executable package.
        with transaction(self.db):
            self.db.execute("UPDATE books SET locked=? WHERE id=?",(cutoff,self.book))

    def test_pending_blocks_both_and_later_pay_succeeds(self):
        i=self.emp()
        t=self.time(i,"2025-03-27")
        self.cash()
        before=ledger(self.c)
        for mode,end,token in [("lock",MARCH,"LOCK"),("yearclose",YEAR,"CLOSE")]:
            self.assertRaisesRegex(Problem,"pending time",self.do,mode,day=end,confirm=token)
            self.assertEqual(ledger(self.c),before)
            self.assertFalse(self.c.info["locked"])
        self.do("timeDecision",id=t,decision="Approved")
        self.do("lock",day=MARCH,confirm="LOCK")
        self.pay(i,start="2025-03-24",end="2025-04-06",day="2025-04-07")
        self.check("5500",16000)
        self.do("yearclose",day=YEAR,confirm="CLOSE")
        self.assertEqual(self.c.info["locked"],YEAR)

    def test_review_privacy_and_dates(self):
        i=self.emp()
        self.time(i)
        self.time(i,"2025-04-01")
        self.do("member",name="reader",role="Bookkeeper")
        view=readiness(Book(self.db,2,self.book),MARCH)
        self.assertEqual(view["timeCount"],1)
        self.assertEqual(view["time"],[])
        self.assertNotIn("E-100",json.dumps(view))
        self.assertFalse(readiness(self.c,"2025-02-28")["blocked"])
        self.assertEqual(readiness(self.c,MARCH)["time"][0]["hours"],800)

    def test_new_work_after_preview(self):
        emp=self.emp()
        self.cash()
        self.assertFalse(readiness(self.c,YEAR)["blocked"])
        other=db_open(self.path)
        try:
            command(other,1,dict(action="hours",request="second-window-1",book=self.book,id=emp,day=MARCH,regular="8"))
        finally:
            other.close()
        self.assertRaises(Problem,self.do,"lock",day=MARCH,confirm="LOCK")
        self.assertRaises(Problem,self.do,"yearclose",day=YEAR,confirm="CLOSE")
        self.assertFalse(self.c.info["locked"])
        self.assertFalse(self.c.events("Year close"))

    def test_time_recovery_is_limited_and_audited(self):
        emp=self.emp()
        t=self.time(emp)
        r=self.time(emp,"2025-03-06")
        later=self.time(emp,"2025-04-12")
        self.legacy_lock()
        self.do("member",name="reader",role="Bookkeeper")
        self.do("staffGrant",user=2,enabled=True)
        req=dict(decision="Approved",note="Original time sheet compared",confirmed="yes")
        self.assertRaises(Problem,self.do,"timeDecision",id=t,decision="Approved")
        for who,key,opt in [(2,t,req),(1,t,dict(req,note="")),(1,later,req),(1,t,dict(req,confirmed="no"))]:
            self.assertRaises(Problem,self.do,"recoverTime",uid=who,id=key,**opt)
        self.do("recoverTime",id=t,**req)
        self.do("recoverTime",id=r,**dict(req,decision="Rejected"))
        self.assertRaises(Problem,self.do,"recoverTime",id=t,**req)
        self.assertEqual(self.c.events("Time decision")[0]["data"]["lock"],MARCH)
        self.assertEqual(ledger(self.c),[])
        self.pay(emp,day="2025-04-02")
        self.check("5500",16000)
        self.assertEqual(self.c.info["locked"],MARCH)

    def test_open_statement_prevents_both_closes(self):
        line=self.cash()
        r=self.bankrow()
        for command in ("lock","yearclose"):
            self.assertRaisesRegex(Problem,"unmatched statement",self.do,command,
                    day=MARCH if command=="lock" else YEAR,confirm="LOCK" if command=="lock" else "CLOSE")
        self.match(r,line)
        self.cash(8)
        self.do("lock",day=MARCH,confirm="LOCK")
        self.assertEqual(self.c.info["locked"],MARCH)

    def test_unpresented_cheque_is_not_a_statement_row(self):
        v=self.do("contact",kind="Supplier",name="V")["event"]
        src=self.do("issue",kind="Expense",contact=v,day="2025-03-15",ref="V1",bank="1000",
                    code="5100",amount="100",memo="Paper",tax="Outside scope",evidence="Test")["event"]
        self.do("issueCheques",bank="1000",ids=[src],serial="700",verified="yes")
        self.do("lock",day=MARCH,confirm="LOCK")
        self.assertFalse(snapshot(self.c,DATES)["cheques"]["register"][0]["cleared"])

    def test_locked_bank_recovery_cannot_post(self):
        line=self.cash()
        r=self.bankrow()
        self.legacy_lock()
        before=ledger(self.c)
        opt=dict(action="recoverBank",reason="Confirmed against archived statement",confirmed="yes")
        self.do("member",name="reader",role="Bookkeeper")
        self.assertRaises(Problem,self.match,r,line)
        self.assertRaises(Problem,self.match,r,line,uid=2,**opt)
        self.assertRaises(Problem,self.match,r,line,end=APRIL,**opt)
        self.assertRaises(Problem,self.match,r,line,**dict(opt,reason=""))
        self.assertRaises(Problem,self.match,r,line,ending="110",**opt)
        self.match(r,line,**opt)
        self.assertEqual(ledger(self.c),before)
        self.assertEqual(self.c.info["locked"],MARCH)
        self.assertFalse(readiness(self.c,MARCH)["blocked"])
        self.assertTrue(self.c.events("Reconciliation")[0]["data"]["recovered"])
        self.assertRaises(Problem,self.match,r,line,**opt)

    def test_late_statement_decision_before_carry_forward(self):
        a=self.cash()
        b=self.cash(50)
        self.match(self.bankrow(),a)
        r=self.bankrow("B",50)
        self.assertRaisesRegex(Problem,"late",self.match,r,b,end=APRIL,ending="150")
        self.assertTrue(snapshot(self.c,DATES)["bankOpen"][0]["held"])
        original=self.c.events("Reconciliation")[0]
        opt=dict(id=r,decision="carry",reason="Settlement timing verified",confirmed="yes")
        self.do("bankReview",**opt)
        self.assertRaises(Problem,self.do,"bankReview",**opt)
        self.match(r,b,end=APRIL,ending="150")
        self.assertEqual(self.c.events("Reconciliation")[0],original)
        self.assertFalse(snapshot(self.c,DATES)["bankOpen"])
        self.assertEqual(len(ledger(self.c)),4)

    def test_exclusion_restoration_and_permissions(self):
        r=self.bankrow()
        self.legacy_lock()
        self.do("member",name="reader",role="Bookkeeper")
        req=dict(id=r,decision="exclude",reason="Duplicate export",confirmed="yes")
        self.assertRaises(Problem,self.do,"bankReview",uid=2,**req)
        self.assertRaises(Problem,self.do,"bankReview",**dict(req,reason=""))
        version=self.do("bankReview",**req)["event"]
        self.assertFalse(readiness(self.c,APRIL)["blocked"])
        self.do("bankReview",**dict(req,decision="restore",version=version,reason="New evidence"))
        self.assertTrue(readiness(self.c,APRIL)["blocked"])
        self.assertEqual(ledger(self.c),[])


    def test_large_closes_and_failure_rollback(self):
        for n in (99,100,250):
            with self.subTest(n=n):
                from .test_kernel import BASE
                self.book=self.do("create",**dict(BASE,name="Year "+str(n)))["book"]
                codes=[str(6000+k) for k in range(n)]
                for code in codes:
                    self.do("account",code=code,name="Activity "+code,kind="Revenue")
                    self.cash(1,code)
                if n==100:
                    self.db.execute("""CREATE TEMP TRIGGER simulated_failure BEFORE INSERT ON events
                      WHEN new.kind='Year close' BEGIN SELECT RAISE(ABORT,'test interruption'); END""")
                    before=ledger(self.c)
                    self.assertRaises(Problem,self.do,"yearclose",day=YEAR,confirm="CLOSE")
                    self.assertEqual(before,ledger(self.c))
                    self.assertFalse(self.c.info["locked"])
                    self.db.execute("DROP TRIGGER simulated_failure")
                self.do("yearclose",day=YEAR,confirm="CLOSE")
                t=trial(self.c)
                self.assertTrue(all(t[k]==0 for k in codes))
                self.assertEqual(t["3100"],-100*n)

    def test_service_date_conflicts_pending_approved_rejected(self):
        emp=self.emp()
        row=self.time(emp)
        change=dict(id=emp,version=emp,change="Change dates")
        self.assertRaisesRegex(Problem,"2025-03-05",self.emp,hire="2025-03-06",**change)
        self.do("timeDecision",decision="Approved",id=row)
        self.assertRaisesRegex(Problem,"2025-03-05",self.emp,end="2025-03-04",status="Terminated",**change)
        self.do("withdrawTime",id=row,note="Incorrect day")
        self.emp(hire="2025-03-06",**change)

    def test_scheduled_award_advance_offset_reversal(self):
        emp=self.emp(openingVacation="0",vacationCredit="0")
        self.time(emp,approve=True,vacation="8")
        award=self.do("leave",day="2025-04-01",bank="vacation",hours="8",id=emp,note="Award")["event"]
        def available(cutoff):
            return snapshot(self.c,dict(DATES,end=cutoff))["staff"][0]["vacationBalance"]
        self.assertEqual(available(MARCH),0)
        self.assertEqual(available(APRIL),800)
        self.assertRaisesRegex(Problem,"Insufficient",self.pay,emp)
        req=dict(id=award,day="2025-03-15",hours="8",note="Authorized advance",confirmed="yes")
        self.assertRaises(Problem,self.do,"advanceLeave",**dict(req,confirmed=""))
        self.assertRaises(Problem,self.do,"advanceLeave",**dict(req,hours="8.01"))
        self.do("advanceLeave",**req)
        self.assertRaises(Problem,self.do,"advanceLeave",**req)
        self.assertEqual(available(MARCH),800)
        run=self.pay(emp)
        self.assertEqual(available(APRIL),0)
        self.do("cancelRun",id=run,day="2025-04-05",ref="C1",reason="Correction")
        self.assertEqual(available(MARCH),0)
        self.assertEqual(available(APRIL),800)

    def test_later_deduction_cannot_be_overdrawn(self):
        emp=self.emp(vacationCredit="0")
        self.time(emp,approve=True,vacation="8")
        self.do("leave",id=emp,day="2025-04-01",bank="vacation",hours="-2",note="Scheduled debit")
        self.assertRaises(Problem,self.pay,emp)
        self.assertFalse(ledger(self.c))

    def test_two_suppliers_original_references(self):
        sources=[self.do("contact",kind="Supplier",name=name)["event"] for name in ("Ink","Paper")]
        p=dict(day="2025-03-15",due=MARCH,ref="001",amount="100",memo="Goods",tax="Outside scope",evidence="Test",code="5100",kind="Bill")
        for contact in sources:
            item=self.do("issue",contact=contact,**p)["event"]
            self.assertEqual(self.c.get(item,"Bill")["ref"],"001")
            self.assertRaisesRegex(Problem,"already exists",self.do,"issue",contact=contact,**p)
        self.check("2000",-20000)
        self.assertEqual([x["ref"] for x in snapshot(self.c,DATES)["documents"]],["001","001"])
        self.assertEqual(len(ledger(self.c)),4)

    def test_only_active_payroll_instrument_clears(self):
        emp=self.emp(method="Cheque",basis="Salary",rate="26000")
        self.pay(emp)
        src=self.c.events("Pay detail")[0]
        for num in ("600","601"):
            ref=self.do("issueCheques",bank="1000",ids=[src["id"]],serial=num,verified="yes")["ids"]
            for status in ("Print requested","Printed"):
                self.do("chequeState",ids=ref,status=status,verified="yes")
            if num=="600":
                self.do("chequeState",ids=ref,status="Void",reason="Misprint",verified="yes")
        self.match(self.bankrow("601",-1000),src["data"]["bankLine"],ending="-1000")
        state=snapshot(self.c,DATES)
        self.assertEqual([x["cleared"] for x in state["cheques"]["register"]],[False,True])
        self.assertEqual(self.c.events("Payroll clearance")[0]["parent"],ref[0])
        self.do("member",name="reader",role="Bookkeeper")
        view=snapshot(Book(self.db,2,self.book),DATES)
        self.assertFalse(any(x["kind"]=="Payroll clearance" for x in view["events"]))
        self.assertEqual(trial(self.c)["1000"],-100000)

