from .test_kernel import Case,OPEN
from .test_staff import DATES
from alder.core import Problem
from alder.workflow import snapshot
from alder.service import ledger
from alder.plans import due_date


class Plans(Case):
    def test_schedule(self):
        ident=self.do("savePlan",name="Rent",frequency="Monthly",end="2025-04-30",
                      payload=dict(OPEN,kind="Journal",action="journal",day="2025-01-31"))["event"]
        self.assertEqual(ledger(self.c),[])
        self.do("postPlan",id=ident,occurrence="2025-01-31")
        self.assertRaises(Problem,self.do,"postPlan",id=ident,occurrence="2025-01-31")
        self.check("1000",100000)
        self.do("skipPlan",id=ident,occurrence="2025-02-28",note="Skip")
        self.do("postPlan",id=ident,occurrence="2025-03-31")
        self.do("stopPlan",id=ident,occurrence="2025-04-30",note="Stop")
        self.assertRaises(Problem,self.do,"postPlan",id=ident,occurrence="2025-04-30")
        self.check("1000",200000)
        self.assertEqual(snapshot(self.c,DATES)["plans"][0]["posted"],2)
        self.assertEqual(due_date("2024-02-29","Yearly",1),"2025-02-28")

    def test_template_rules(self):
        self.assertRaises(Problem,self.do,"savePlan",name="Pay",frequency="Monthly",payload=dict(action="payRun"))
        self.assertRaises(Problem,self.do,"savePlan",name="Opening",frequency="Monthly",payload=dict(OPEN,action="journal"))
        self.assertEqual(ledger(self.c),[])

    def test_recurring_invoice(self):
        customer=self.do("contact",kind="Customer",name="Sale")["event"]
        p=dict(action="issue",kind="Invoice",day="2025-03-01",due="2025-03-21",ref="I-1",memo="Test",
               contact=customer,amount="50",code="4100",tax="Outside scope",evidence="Sample")
        ident=self.do("savePlan",name="Monthly retainer",frequency="Monthly",payload=p)["event"]
        self.check("1100",0)
        self.do("postPlan",id=ident,occurrence="2025-03-01",ref="I-1")
        self.do("postPlan",id=ident,occurrence="2025-04-01",ref="I-2")
        self.assertEqual(self.c.events("Invoice")[-1]["data"]["due"],"2025-04-21")
        self.check("1100",10000)

