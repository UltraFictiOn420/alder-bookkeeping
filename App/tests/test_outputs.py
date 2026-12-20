import base64
from io import BytesIO
from zipfile import ZipFile
from .test_kernel import Case
from .test_staff import PERSON,PERIOD,DATES
from alder.workbook import export
from alder.workflow import snapshot
from alder.core import Book,Problem


class Output(Case):
    def test_authorized_export(self):
        emp=self.do("employee",**dict(PERSON,basis="Salary",rate="52000"))["event"]
        self.do("payRun",staff=[dict(id=emp,version=emp,employee={"CPP":"12.34"})],**PERIOD)
        self.do("member",name="reader",role="Bookkeeper")
        reader=Book(self.db,2,self.book)
        self.assertRaises(Problem,export,reader,dict(DATES,report="Employee earnings"))
        for c,allowed in [(self.c,True),(reader,False)]:
            b=export(c,dict(DATES,report="all"))
            with ZipFile(BytesIO(base64.b64decode(b["bytes"]))) as z:
                self.assertIsNone(z.testzip())
                raw=b"".join(z.read(k) for k in z.namelist())
                self.assertEqual(b"Employee roster" in raw,allowed)
                self.assertEqual(b"Ada North" in raw,allowed)
                self.assertNotIn(b"780-555",raw)
                self.assertNotIn(b"govLast",raw)
                self.assertNotIn(b"bankLast",raw)
                self.assertNotIn(b"<f>",raw)
        r=snapshot(self.c,DATES)["reports"]
        self.assertEqual(r["Deductions by employee"]["rows"][0][-2],1234)
        self.assertEqual(r["Employee earnings"]["rows"][0][-2],198766)

    def test_workbook_text(self):
        self.do("journal",kind="Journal",memo="=1+1 & <safe>",day="2025-05-31",lines=[dict(code="1000",debit="13.75"),dict(code="3000",credit="13.75")])
        b=export(self.c,dict(DATES,report="General ledger"))
        with ZipFile(BytesIO(base64.b64decode(b["bytes"]))) as z:
            xml=z.read("xl/worksheets/sheet1.xml")
            self.assertIn(b"=1+1 &amp; &lt;safe&gt;",xml)
            self.assertNotIn(b"<f>",xml)
            self.assertIn(b"<v>13.75</v>",xml)

    def test_aging_and_payment(self):
        customer=self.do("contact",kind="Customer",name="Marigold")["event"]
        eid=self.do("issue",kind="Invoice",day="2025-09-04",due="2025-10-01",memo="Brief",amount="100",
                    contact=customer,code="4100",ref="B-1",evidence="Sample",tax="Outside scope")["event"]
        self.do("settle",id=eid,ref="P-01",day="2025-11-15",amount="23.45",bank="1000")
        r=snapshot(self.c,DATES)["reports"]
        self.assertEqual(r["Customer aging summary"]["rows"][0][-2:],[7655,7655])
        self.assertEqual(r["Sales by customer"]["rows"][0][-1],10000)
        self.assertEqual(r["Receipts and payments"]["rows"][0][-3],2345)
        self.assertEqual(snapshot(self.c,dict(DATES,end="2025-10-05"))["reports"]["Customer aging summary"]["rows"][0][-1],10000)

