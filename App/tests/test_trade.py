from .test_kernel import Case, BASE, OPEN
from alder.core import Problem, Book
from alder.service import trial,ledger
from alder.trade import open_item
from alder.banking import preview

D="2025-03-15"

class Trade(Case):
    def setUp(self):
        super().setUp()
        self.customer = self.do("contact",kind="Customer",name="Pine")["event"]
        self.supplier = self.do("contact",kind="Supplier",name="Ink")["event"]

    def issue(self,kind="Invoice",**opts):
        d = dict(kind=kind,contact=self.customer if kind=="Invoice" else self.supplier,day=D,due=D,ref="A1",
                 code="4100" if kind=="Invoice" else "5100",amount="100",memo="Studio",tax="Outside scope",evidence="fixture")
        return self.do("issue",**{**d,**opts})["event"]

    def test_partial(self):
        i = self.issue()
        self.do("settle",id=i,bank="1000",amount="40",ref="p1",day=D)
        self.check("1100",6000)
        self.assertRaises(Problem,self.do,"settle",id=i,bank="1000",amount="61",ref="p2",day=D)
        self.assertRaises(Problem,self.do,"credit",id=i,ref="c1",memo="full",day=D)
        self.assertRaises(Problem,self.issue)
        self.check("4100",-10000)
        b = self.issue("Bill",amount="80")
        self.do("settle",id=b,bank="1000",amount="20",ref="p3",day=D)
        self.check("2000",-6000)
        self.assertRaises(Problem,self.issue,"Expense",bank="1000",amount="5")
        self.check("1000",2000)
        self.issue("Expense",bank="1000",amount="5",distinct="yes",distinctFrom=b,
                   distinctReason="A separate cash sale reused the supplier reference")
        self.check("1000",1500)

    def test_credit(self):
        b = self.issue("Bill")
        self.do("credit",id=b,ref="C1",memo="return",day=D)
        self.check("2000",0)
        self.check("5100",0)

    def test_bank(self):
        self.do("journal",**OPEN)
        source=dict(bank="1000",csv="date,description,amount,reference\n2025-03-01,Opening,1000,1001")
        self.assertFalse(preview(self.c,source)[0]["duplicate"])
        self.assertEqual(self.do("import",**source)["added"],1)
        self.assertEqual(self.do("import",**source)["added"],0)
        pair=dict(row=self.c.events("Bank row")[0]["id"],line=ledger(self.c)[0]["id"])
        options=dict(bank="1000",day=D,pairs=[pair])
        self.assertRaises(Problem,self.do,"reconcile",ending="999.99",**options)
        self.do("reconcile",ending="1000",**options)
        self.assertRaises(Problem,self.do,"reconcile",ending="1000",**options)

    def test_contact_isolation(self):
        other = self.do("create",**BASE)["book"]
        party = self.do("contact",book=other,name="Other",kind="Customer")["event"]
        self.assertRaises(Problem,self.issue,contact=party)

    def test_fx(self):
        i = self.issue(currency="USD",rate="1.35",quote="invoice")
        for n,amount,rate in [("1","40","1.36"),("2","60","1.34")]:
            self.do("settle",id=i,bank="1000",ref=n,day=D,amount=amount,rate=rate,quote="statement")
        self.check("1100",0)
        self.check("4900",20)
        self.check("1000",13480)

