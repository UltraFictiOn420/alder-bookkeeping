"""Independent review examples re-created from the 20 December 2026 PDF."""
from itertools import permutations
from contextlib import closing
from datetime import date
from .test_kernel import Case,BASE
from .test_staff import PERSON,PERIOD
from alder.core import Book,Problem,transaction,db_open,decimal_text
from alder import alberta,practice_pay,banking
from alder.workflow import snapshot
from alder.service import trial
from alder.closing import readiness
from run import verify


class Review(Case):
    def seed(self,book,purchase=False):
        rule=self.do("rule",book=book,region="AB",components=[dict(type="GST",rate="5")],name="Training",
           version="a",source="https://test.example/tax",verified="2025-01-01",day="2025-01-01",scope="Test")["event"]
        self.do("approve",book=book,id=rule,confirm="APPROVE")
        for kind in (["Invoice","Bill"] if purchase else ["Invoice"]):
            cid=self.do("contact",book=book,name=kind,kind="Customer" if kind=="Invoice" else "Supplier")["event"]
            self.do("issue",book=book,contact=cid,kind=kind,ref=kind,day="2025-03-15",due="2025-03-31",amount="100",
                  memo="Test",evidence="Sample",code="4100" if kind=="Invoice" else "5100",tax=str(rule),recover=kind=="Bill")

    def test_F01_all_orders(self):
        for dates in permutations(["29","30","31"]):
            book=self.do("create",**dict(BASE,name="-".join(dates)))["book"]
            self.seed(book)
            for i,d in enumerate(dates):
                args=dict(book=book,bank="1000",day="2025-03-"+d,ref=d,memo="Test",amount="5")
                if not i:self.do("taxpayment",**args)
                else:self.assertRaises(Problem,self.do,"taxpayment",**args)
            with closing(db_open(self.path)) as db:
                c=Book(db,1,book)
                self.assertEqual(trial(c)["2100"],0)
                self.assertEqual(trial(c)["1000"],-500)
        verify(self.db)

    def test_F01_legacy_excess_blocks_closing(self):
        self.seed(self.book)
        with transaction(self.db):
            j=self.c.post("2025-03-31","Legacy excess","Tax remittance",[("2100",1000),("1000",-1000)])
            self.c.event("Tax remittance","2025-03-31",dict(amount=1000,recovery=0),"OLD",j)
        self.assertTrue(readiness(self.c,"2025-03-31")["taxAlerts"])
        self.assertRaisesRegex(Problem,"excess",self.do,"lock",day="2025-03-31",confirm="LOCK")

    def test_F17_recovery_and_zero_cash(self):
        self.seed(self.book,True)
        self.do("taxpayment",day="2025-03-31",ref="A",memo="Offset",amount="0",recovery="5")
        self.assertRaises(Problem,self.do,"taxpayment",day="2025-03-30",ref="B",memo="Offset",amount="0",recovery="1")
        self.assertEqual([trial(self.c)[k] for k in ("1000","1300","2100")],[0,0,0])

    def sample(self,k):
        with transaction(self.db):
            return Book(self.db,1,alberta.begin(self.db,1,k,date(2026,12,20))["book"])

    def test_F02_partial(self):
        c=self.sample("Studio")
        current=lambda:practice_pay.current(c,c.events())
        item=current()
        self.assertEqual(item["summary"]["gross"],1053850)
        jamie=next(e for e in c.events("Employee") if e["ref"]=="JD-103")
        self.do("payRun",book=c.id,start="2026-12-01",end="2026-12-01",day="2026-12-15",ref="SHORT",
                bank="1000",verified="yes",staff=[dict(id=jamie["id"],version=next(x["version"] for x in item["staff"] if x["id"]==jamie["id"]))])
        def post(p):
            return self.do("payRun",book=c.id,verified="yes",**{k:p[k] for k in ("staff","start","end","day","bank","ref")})
        q=current()
        self.assertEqual(q["summary"]["gross"],812700)
        post(q)
        left=current()
        self.assertEqual((left["start"],left["unpaid"][0]["shifts"],left["unpaid"][0]["hours"]),("2026-12-02",10,8200))
        self.assertEqual(left["summary"]["gross"],219950)
        self.assertRaises(Problem,self.do,"practiceNext",book=c.id,id=item["id"],confirm="yes")
        final=post(left)
        self.assertFalse(current()["staff"])
        self.do("cancelRun",book=c.id,id=final["event"],day="2026-12-16",ref="VOID",reason="Correction")
        self.assertEqual(current()["unpaid"][0]["hours"],8200)
        post(current())
        self.assertFalse(current()["staff"])
        verify(self.db)

    def test_F03_live_answer(self):
        c=self.sample("Landscape & snow")
        def answer(n):
            return self.do("fieldExercise",book=c.id,result=decimal_text(n))["correct"]
        def state():
            return snapshot(c,dict(start="2026-06-01",end="2026-11-30"))
        self.assertTrue(answer(5219700))
        j=self.do("journal",book=c.id,day="2026-06-30",kind="Journal",memo="Cash sale",lines=[
            dict(code="1000",debit="100"),dict(code="4100",credit="100")])["journal"]
        self.assertFalse(state()["exercise"]["challenge"]["solved"])
        self.assertTrue(answer(5229700))
        self.do("reverse",book=c.id,id=j,day="2026-06-30",memo="Void")
        self.assertFalse(answer(5229700))
        self.assertTrue(answer(5219700))
        party=c.events("Customer")[0]
        inv=self.do("issue",book=c.id,kind="Invoice",ref="NEW",contact=party["id"],day="2026-11-30",due="2026-11-30",
            code="4100",amount="60000",tax="Outside scope",evidence="Test",memo="Extra")["event"]
        self.assertTrue(answer(max(x[1] for x in state()["reports"]["Monthly results"]["rows"])))
        self.do("credit",book=c.id,id=inv,ref="LESS",day="2026-11-30",memo="Return")
        self.assertTrue(answer(5219700))

    def test_F04_occurrences(self):
        for other in ("X","Y"):
            c=Book(self.db,1,self.do("create",**dict(BASE,name=other))["book"])
            source="date,description,amount,reference\n2025-03-01,POS,-4,"
            packet=dict(bank="1000",csv=source+"X\n2025-03-01,POS,-4,"+other)
            r=banking.preview(c,packet)
            self.assertTrue(r[1]["conflict"])
            self.assertRaises(Problem,self.do,"import",book=c.id,**packet)
            self.assertEqual(self.do("import",book=c.id,**packet,decisions={r[1]["review"]:"keep"})["added"],2)
            self.assertEqual(self.do("import",book=c.id,**packet)["added"],0)
            third=dict(bank="1000",csv=source+"Z")
            self.assertTrue(banking.preview(c,third)[0]["conflict"])
            self.assertRaises(Problem,self.do,"import",book=c.id,**third)

    def test_F08_F09_void_and_split(self):
        ident=self.do("employee",**PERSON)["event"]
        for n in ("01","08"):
            row=self.do("hours",id=ident,day="2025-03-"+n,regular="8")["event"]
            self.do("timeDecision",id=row,decision="Approved",note="Checked")
        pay=lambda a,b:self.do("payRun",staff=[dict(id=ident,version=ident)],**dict(PERIOD,
              start="2025-03-"+a,end="2025-03-"+b,ref="P"+a))["event"]
        p,q=pay("01","07"),pay("08","14")
        self.assertEqual(sum(x["data"]["vacationCredit"] for x in self.c.events("Pay detail")),200)
        for key in (q,p):
            self.do("cancelRun",id=key,ref="R"+str(key),day="2025-03-17",reason="Split correction")
        self.assertEqual(trial(self.c)["5500"],0)
        prior=snapshot(self.c,dict(start="2025-03-01",end="2025-03-16"))
        self.assertEqual([r[-2:] for r in prior["reports"]["Timesheets"]["rows"]],[["Paid","Approved"]]*2)
        g=self.do("payroll",name="Group",employee={"EI":"50"},employer={"EI":"50"},day="2025-03-18",ref="G",amount="900",bank="1000")["event"]
        self.do("cancelRun",id=g,ref="Void group",day="2025-03-19",reason="Correction")
        self.assertEqual(trial(self.c)["5500"],0)
        verify(self.db)

    def test_F05_crossed_matching(self):
        from alder.corrections import matches
        from alder.service import ledger
        for i in (1,2):
            self.do("journal",kind="Journal",day="2025-03-01",memo=f"Payment {i}",lines=[
                dict(code="1000",debit="40"),dict(code="4100",credit="40")])
        self.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-01,Payment 1,40,A\n2025-03-01,Payment 2,40,B")
        r=[x["id"] for x in self.c.events("Bank row")]
        l=[x["id"] for x in ledger(self.c) if x["code"]=="1000"]
        self.do("reconcile",bank="1000",pairs=[dict(row=x,line=y) for x,y in zip(r,l[::-1])],ending="80",day="2025-03-31")
        self.do("reconcile",bank="1000",pairs=[],ending="80",day="2025-04-30")
        change=dict(day="2025-05-02",first=r[0],second=r[1],line0=l[1],line1=l[0],reason="Crossed")
        self.do("swapMatches",**change)
        self.assertRaises(Problem,self.do,"swapMatches",**change)
        self.assertEqual({x["bankrow"]:x["line"] for x in matches(self.c)},dict(zip(r,l)))
        self.assertEqual(len(self.c.events("Match correction")[0]["data"]["checked"]),2)
        self.assertEqual(self.db.execute("SELECT line FROM matches WHERE bankrow=?",(r[0],)).fetchone()[0],l[1])
        self.do("lock",day="2025-03-31",confirm="LOCK")
        self.assertRaises(Problem,self.do,"swapMatches",**dict(change,line0=l[0],line1=l[1]))

    def doc(self,t="Invoice",ref="A",value="100"):
        kind="Customer" if t=="Invoice" else "Supplier"
        if not self.c.events(kind):self.do("contact",kind=kind,name=kind)
        return self.do("issue",kind=t,ref=ref,amount=value,contact=self.c.events(kind)[0]["id"],code="4100" if t=="Invoice" else "5100",
           memo=ref,evidence="Test",tax="Outside scope",day="2025-03-01",due="2025-03-31")["event"]

    def view(self,end="2025-03-31"):
        return snapshot(self.c,dict(start="2025-03-01",end=end))

    def test_F06_both_sides(self):
        for t in ["Invoice","Bill"]:
            a,b=self.doc(t,"A"),self.doc(t,"B")
            payment=self.do("settle",id=a,ref=t,amount="40",bank="1000",day="2025-03-02")["event"]
            before=trial(self.c)
            self.do("movePayment",id=payment,source=a,target=b,reason="Applied to wrong document",day="2025-03-11")
            self.assertEqual(before,trial(self.c))
            for end,expected in [("2025-03-10",[6000,10000]),("2025-03-11",[10000,6000])]:
                state=self.view(end)
                self.assertEqual([x["open"] for x in state["documents"] if x["kind"]==t],expected)
                self.assertEqual(state["stats"]["arDifference"],0)
                self.assertEqual(state["stats"]["apDifference"],0)

    def test_F07_partial_and_credit(self):
        a=self.doc()
        self.do("settle",id=a,ref="P",amount="40",bank="1000",day="2025-03-02")
        self.do("credit",id=a,ref="C",memo="Price",amount="25",day="2025-03-04")
        view=self.view()
        self.assertEqual(view["reports"]["Party statements"]["rows"][0][6:9],[4000,2500,3500])
        self.assertEqual(trial(self.c)["1100"],3500)
        self.assertEqual(trial(self.c)["1000"],4000)
        self.assertEqual(trial(self.c)["4100"],-7500)
        b=self.doc("Bill","AP1")
        self.do("settle",id=b,bank="1000",ref="B",amount="100",day="2025-03-02")
        target=self.doc("Bill","AP2")
        for i,use in enumerate(("refund",target)):
            key=self.do("credit",id=b,ref="CR"+str(i),memo="Adjustment",amount="25",day="2025-03-08")["event"]
            packet=dict(id=key,ref="U"+str(i),reason="Reviewed",bank="1000",day="2025-03-10")
            self.do("useCredit",target=use,**packet)
            self.assertRaises(Problem,self.do,"useCredit",target=target if i==0 else "refund",**packet)
        self.assertEqual(trial(self.c)["1160"],0)
        self.assertEqual(trial(self.c)["2000"],-7500)
        self.assertEqual(self.view()["stats"]["apDifference"],0)
        verify(self.db)

    def test_F12_physical_return(self):
        args=dict(name="Item",sku="ABC",day="2025-03-01")
        self.do("receive",**args,units="10",amount="20",bank="1000",ref="Receipt")
        issue=self.do("consume",**args,units="2",ref="Sale")["event"]
        a=self.doc(value="24")
        self.do("credit",id=a,ref="C",memo="Restock",day="2025-03-02",returnTo="restock",stock=issue)
        self.assertEqual(trial(self.c)["1200"],2000)
        self.assertEqual(trial(self.c)["5000"],0)
        self.assertEqual(sum(x["data"]["units"] for x in self.c.events("Stock")),10)
        self.assertRaises(Problem,self.do,"credit",id=self.doc(ref="Other"),ref="C2",memo="Reuse",
                day="2025-03-04",returnTo="restock",stock=issue)
        self.assertEqual(trial(self.c)["1200"],2000)
        verify(self.db)

