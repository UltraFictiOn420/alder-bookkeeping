"""Every template must support a real first payroll and real, linked transaction history."""
from datetime import date
from .test_kernel import Case,BASE
from alder.core import Problem,Book,transaction,db_open,init
from alder import practice_pay,alberta,staff
from alder.practice import SCENARIOS
from alder.service import trial
from alder.workflow import snapshot,download
from run import verify


class CompletePractice(Case):
    def pay(self,c,p,rows=None):
        return self.do("payRun",book=c.id,verified="yes",staff=rows or p["staff"],
               **{k:p[k] for k in ("bank","start","day","end","ref")})

    def create_sample(self,name="Studio",today=date(2026,12,20)):
        with transaction(self.db):
            ident=alberta.begin(self.db,1,name,today)["book"]
        return Book(self.db,1,ident)

    def payday(self,c):
        return practice_pay.current(c,c.events())

    def reopen(self,c):
        self.db.close()
        init(self.path)
        self.db=db_open(self.path)
        self.addCleanup(self.db.close)
        verify(self.db)
        return Book(self.db,1,c.id)

    def test_payday_and_subledgers_all_companies(self):
        names=set()
        for scenario in SCENARIOS:
            with self.subTest(scenario=scenario):
                c=self.create_sample(scenario)
                s=snapshot(c,dict(start="2026-06-01",end="2026-12-20"))
                self.assertEqual(s["stats"]["arDifference"],0)
                self.assertEqual(s["stats"]["apDifference"],0)
                self.assertGreater(s["stats"]["cash"],0)
                self.assertEqual(len(s["unfinished"]),2)
                self.assertEqual(len(s["plans"]),2)
                self.assertTrue(s["bankOpen"])
                self.assertEqual(len(s["staff"]),5)
                for e in s["staff"]:
                    names.add((e["first"],e["last"]))
                    for k in "department job email phone hire street postal emergencyName emergencyPhone rate cycle provider benefitPlan classification location federalForm regionalForm method reviewDate".split():
                        self.assertTrue(e[k],(scenario,e["code"],k))
                    self.assertIn(".example",e["email"])
                for k,n in [("Customer",10),("Supplier",8),("Invoice",42),("Bill",29),("Payroll",12),
                        ("Pay detail",52),("Reconciliation",5),("Personnel file",5),("Employee memo",5),
                        ("Repayment",6),("Asset",2),("Depreciation",12),("Budget",35),("Order",5),
                        ("Order closed",2),("Remittance",5),("Credit",2),("Cheque",3),("Transfer",2)]:
                    self.assertEqual(len(c.events(k)),n,k)
                self.assertGreaterEqual(len(c.events("File")),18)
                self.assertEqual(len({x["data"]["sku"] for x in c.events("Stock")}),3)
                self.assertEqual(len(c.events("Tax remittance")),2)
                for e in c.events("Customer")+c.events("Supplier"):
                    self.assertTrue(e["data"]["person"] and e["data"]["terms"] and e["data"]["address"])
                    self.assertTrue(any(v["kind"] in ("Invoice","Bill","Expense") for v in c.events(parent=e["id"])))
                for e in c.events("Personnel file")+c.events("File"):
                    self.assertTrue(download(c,dict(id=e["id"]))["bytes"].startswith("JVBER"))
                self.assertEqual(len(s["reports"]["Employee year to date"]["rows"]),5)
                p=s["payday"]
                self.assertEqual((p["start"],p["end"]),("2026-12-01","2026-12-15"))
                self.assertEqual(len(p["details"]),5)
                self.assertTrue(all(e["regular"] and e["gross"]>e["net"]>0 and e["extra"]>0 for e in p["details"]))
                for key in ("sick","vacation","overtime"):
                    self.assertGreater(sum(e[key] for e in p["details"]),0)
                auto=c.info["country"]=="CA" and c.info["region"]!="QC"
                self.assertEqual(len(c.events("Payroll tax setup")),5 if auto else 0)
                self.assertTrue(all((x.get("calc")=="cra")==auto for x in p["staff"]))
                before=trial(c)
                self.pay(c,p)
                self.assertRaises(Problem,self.pay,c,p)
                after=trial(c)
                self.assertEqual(before["1000"]-after["1000"],p["summary"]["net"])
                self.assertEqual(before["2200"]-after["2200"],p["summary"]["withheld"]+p["summary"]["extra"])
                self.assertEqual(sum(after.values()),0)
                self.assertEqual(len(c.events("Pay detail")),57)
                self.assertEqual(self.payday(c)["staff"],[])
        self.assertEqual(len(names),75)
        verify(self.db)

    def test_reopen_partial_then_new_year(self):
        c=self.create_sample()
        p=self.payday(c)
        self.pay(c,p,p["staff"][:1])
        c=self.reopen(c)
        q=self.payday(c)
        self.assertEqual(len(q["details"]),4)
        self.assertNotEqual(p["ref"],q["ref"])
        self.assertRaises(Problem,self.do,"practiceNext",book=c.id,id=p["id"],confirm="yes")
        self.pay(c,q)
        self.assertRaises(Problem,self.do,"practiceNext",book=c.id,id=p["id"],confirm="yes")
        t=next(t for t in staff.state(c.events())[1].values() if t["status"]=="Pending")
        self.do("timeDecision",book=c.id,id=t["id"],decision="Approved",note="Job log verified")
        for end in ("2026-12-31","2027-01-15","2027-01-31","2027-02-15","2027-02-28"):
            current=self.payday(c)
            self.do("practiceNext",book=c.id,id=current["id"],confirm="yes")
            self.assertRaises(Problem,self.do,"practiceNext",book=c.id,id=current["id"],confirm="yes")
            q=self.payday(c)
            self.assertEqual(q["end"],end)
            self.pay(c,q)
        c=self.reopen(c)
        rows=[v["data"] for v in c.events("Pay detail")]
        self.assertEqual(len(rows),82)
        self.assertTrue(all(v.get("cra") for v in rows))
        used=[eid for v in rows for eid in v["times"]]
        self.assertEqual(len(used),len(set(used)))
        self.assertEqual(sum(trial(c).values()),0)

    def test_isolated_copies_and_legacy_books(self):
        self.assertIsNone(self.payday(self.c))
        self.assertRaises(Problem,self.do,"practiceNext",id=1,confirm="yes")
        self.assertFalse(self.c.events())
        original=self.create_sample()
        prior=trial(original)
        self.do("answer",book=original.id,id=1,answer=2)
        another=self.create_sample()
        self.pay(another,self.payday(another))
        self.assertEqual(prior,trial(original))
        self.assertEqual(len(original.events("Attempt")),1)
        self.assertEqual(len(another.events("Attempt")),0)
        self.assertRaises(Problem,self.do,"practiceNext",book=original.id,id=self.payday(another)["id"],confirm="yes")
        self.assertFalse(self.c.events())
        self.assertRaises(Problem,Book,self.db,2,original.id)

    def test_leap_and_table_boundaries(self):
        for today in [date(2024,2,1),date(2026,1,1),date(2027,1,1),date(2027,7,1),date(2028,2,29)]:
            c=self.create_sample("Farm equipment repair",today)
            p=self.payday(c)
            self.assertEqual(p["start"],today.replace(day=1).isoformat())
            self.pay(c,p)
            self.assertEqual(sum(trial(c).values()),0)

