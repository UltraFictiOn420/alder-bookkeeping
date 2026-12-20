from .test_kernel import Case, BASE, OPEN
from alder.trade import tax_rule
from alder.reports import projections
from alder.core import REGIONS, Problem
from alder.service import trial

class Rules(Case):
    def rule(self,region,parts,**opt):
        return self.do("rule",region=region,components=[dict(type=t,rate=r) for t,r in parts],name="Test "+region,version="1",
                       source="https://example.org/test-fixture",verified="2025-04-01",day="2025-04-01",scope="Synthetic test only",**opt)["event"]

    def doc(self,rule,kind="Invoice",**args):
        customer = self.do("contact",name=kind+str(rule)+str(self.db.total_changes),
                           kind="Customer" if kind=="Invoice" else "Supplier")["event"]
        return self.do("issue",**{**dict(contact=customer,kind=kind,day="2025-05-01",due="2025-05-31",ref=kind,amount="100",
                       code="4100" if kind=="Invoice" else "5100",tax=str(rule),memo="Sample",evidence="Verified"),**args})["event"]

    def approve(self,r):
        self.do("approve",id=r,confirm="APPROVE")

    def test_canada(self):
        self.assertEqual(len(REGIONS["CA"]),13)
        self.assertRaises(Problem,self.rule,"AB",[("City","5")])
        self.assertRaises(Problem,self.rule,"AB",[("QST","5")])
        r=self.rule("QC",[("GST","5"),("QST","9.975")],end="2025-05-31")
        self.assertRaises(Problem,self.doc,r)
        self.approve(r)
        self.assertRaises(Problem,self.doc,r,day="2025-03-31")
        self.assertRaises(Problem,self.doc,r,day="2025-06-01",due="2025-06-02")
        self.doc(r)
        self.doc(r,"Bill",recover=True)
        self.check("1300",1498)
        self.check("2100",-1498)
        self.check("1100",11498)
        self.check("5100",10000)
        s=projections(self.c,"2025-05-01","2025-05-31")["stats"]
        for key in ("arDifference","apDifference","taxDifference","inputDifference","profit"):
            self.assertEqual(s[key],0)

    def test_us(self):
        self.book=self.do("create",**{**BASE,"country":"US","region":"CA","currency":"USD","framework":"US GAAP"})["book"]
        self.assertEqual(len(REGIONS["US"]),51)
        self.assertRaises(Problem,self.rule,"CA",[("GST","5")])
        r=self.rule("CA",[("State","5"),("City","1.25")])
        self.approve(r)
        self.doc(r)
        self.assertRaises(Problem,self.doc,r,"Bill",recover=True)
        u=self.rule("NY",[("Use","7")])
        self.approve(u)
        self.doc(u,"Bill")
        self.check("2100",-1325)
        self.check("5100",10700)
        self.check("2000",-10000)

    def test_historical(self):
        self.do("journal",**OPEN)
        d=self.doc("Exempt")
        self.do("settle",id=d,bank="1000",amount="40",day="2025-06-01",ref="S1")
        self.check("1100",6000)
        p=projections(self.c,"2025-05-01","2025-05-31")
        self.assertEqual(p["documents"][0]["open"],10000)
        self.assertEqual(p["stats"]["profit"],10000)
        self.assertEqual(p["stats"]["equity"],110000)
        self.assertEqual(p["stats"]["assets"],110000)
        self.assertEqual(p["reports"]["Trial balance"]["rows"][-1][-2:],[110000,110000])


    def test_tax_payment(self):
        r=self.rule("AB",[("GST","5")])
        self.approve(r)
        self.doc(r)
        self.doc(r,"Expense",amount="20",bank="1000",recover=True)
        self.do("taxpayment",day="2025-06-15",bank="1000",ref="R1",memo="Reviewed",amount="4",recovery="1")
        self.check("1300",0)
        self.check("2100",0)
        s=projections(self.c,"2025-01-01","2025-06-30")["stats"]
        self.assertEqual(s["taxDifference"],0)
        self.assertEqual(s["inputDifference"],0)

    def test_expense_correction(self):
        r=self.rule("AB",[("GST","5")])
        self.approve(r)
        doc=self.doc(r,"Expense",amount="100",bank="1000",recover=True)
        self.do("reverse",day="2025-06-15",id=self.c.get(doc,"Expense")["journal"],memo="Correction")
        s=projections(self.c,"2025-01-01","2025-06-30")["stats"]
        self.assertEqual(s["inputDifference"],0)
        self.assertEqual(s["profit"],0)

