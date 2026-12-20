"""Exercise print lifecycle, privacy, stock numbering and journal boundaries."""
import json
from .test_kernel import Case
from .test_staff import PERSON,PERIOD,DATES
from alder.core import Problem,Book
from alder.workflow import snapshot
from alder.service import ledger

DAY="2025-03-15"


class Cheques(Case):
    def setUp(self):
        super().setUp()
        self.vendor=self.do("contact",kind="Supplier",name="Ink and Co")["event"]
        self.expense=self.purchase("Expense","EXP-1")

    def purchase(self,kind,ref,bank="1000"):
        return self.do("issue",kind=kind,contact=self.vendor,day=DAY,due=DAY,ref=ref,bank=bank,
            code="5100",amount="100",memo="Office paper",tax="Outside scope",evidence="fixture")["event"]

    def state(self):
        return snapshot(self.c,DATES)["cheques"]

    def reserve(self,ids,start="50"):
        return self.do("issueCheques",bank="1000",ids=ids,serial=start,verified="yes")["ids"]

    def action(self,ids,status,why=""):
        return self.do("chequeState",ids=ids,status=status,reason=why,verified="yes")

    def test_batch(self):
        bill=self.purchase("Bill","B-201")
        self.do("settle",id=bill,bank="1000",amount="40",ref="PAY-3",day=DAY)
        rows=self.state()["ready"]
        self.assertEqual(sorted(x["amount"] for x in rows),[4000,10000])
        self.assertEqual({x["payee"] for x in rows},{"Ink and Co"})
        ids=[x["source"] for x in rows]
        self.assertRaises(Problem,self.reserve,ids,"999999999")
        numbers=self.reserve(ids)
        self.assertEqual([x["serial"] for x in self.state()["register"]],[50,51])
        self.assertRaises(Problem,self.reserve,ids,"70")
        self.assertRaises(Problem,self.action,numbers,"Printed")
        self.action(numbers,"Print requested")
        self.assertRaises(Problem,self.action,numbers,"Print requested")
        self.action(numbers,"Print requested","Paper tray empty")
        self.action(numbers,"Printed")
        self.assertRaises(Problem,self.action,numbers,"Print requested","Duplicate")
        self.check("1000",-14000)
        self.assertEqual(len(ledger(self.c)),6)

    def test_reissue_and_rollback(self):
        ids=self.reserve([self.expense],"51")
        self.assertRaises(Problem,self.action,ids,"Void")
        j=self.c.get(self.expense,"Expense")["journal"]
        self.assertRaises(Problem,self.do,"reverse",day=DAY,id=j,memo="Cancelled")
        self.action(ids,"Void","Misfeed")
        other=self.purchase("Expense","EXP-2")
        self.assertRaises(Problem,self.reserve,[other,self.expense],"50")
        self.assertEqual(len(self.state()["ready"]),2)
        self.assertRaises(Problem,self.reserve,[self.expense],"51")
        new=self.reserve([self.expense],"52")
        self.assertEqual(self.state()["register"][-1]["replacement"],ids[0])
        self.action(new,"Void","Returned")
        self.do("reverse",day=DAY,id=j,memo="Cancelled")
        self.assertRaises(Problem,self.reserve,[self.expense],"55")
        self.check("1000",-10000)

    def test_clear(self):
        ids=self.reserve([self.expense])
        self.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-15,Paper,-100,50")
        line=next(x["id"] for x in ledger(self.c) if x["code"]=="1000")
        self.do("reconcile",ending="-100",bank="1000",day=DAY,pairs=[dict(row=self.c.events("Bank row")[0]["id"],line=line)])
        self.assertTrue(self.state()["register"][0]["cleared"])
        self.assertRaises(Problem,self.action,ids,"Void","Lost")
        self.assertRaises(Problem,self.action,ids,"Print requested")

    def test_personal(self):
        direct=self.do("employee",**PERSON)["event"]
        emp=self.do("employee",**dict(PERSON,code="E-105",first="Billie",basis="Salary",rate="26000",method="Cheque"))["event"]
        self.do("hours",id=direct,day="2025-03-01",regular="8")
        self.do("timeDecision",id=self.c.events("Time record")[0]["id"],decision="Approved")
        batch=self.do("payRun",staff=[dict(id=p,version=p) for p in [direct,emp]],**PERIOD)["event"]
        rows=[x for x in self.state()["ready"] if x["pay"]]
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["amount"],100000)
        ids=self.reserve([rows[0]["source"]])
        self.action(ids,"Print requested")
        self.do("member",name="reader",role="Bookkeeper")
        view=snapshot(Book(self.db,2,self.book),DATES)
        self.assertNotIn("Billie",json.dumps(view))
        self.assertEqual(view["cheques"]["register"],[])
        self.assertRaises(Problem,self.do,"chequeState",2,ids=ids,status="Printed")
        args=dict(id=batch,day="2025-03-20",ref="V-1",reason="Returned payment")
        self.assertRaises(Problem,self.do,"cancelRun",**args)
        self.action(ids,"Void","Spoiled cheque")
        self.do("cancelRun",**args)
        self.assertFalse(any(x["pay"] for x in self.state()["ready"]))

    def test_offsets(self):
        base=dict(bank="1000",template="Print sample",layout="Middle",dateStyle="DDMMYYYY")
        self.assertRaises(Problem,self.do,"chequeLayout",**base,nameX="10.01")
        self.do("chequeLayout",**base,nameY="-0.55")
        self.assertEqual(self.state()["layouts"]["1000"]["nameY"],-55)

