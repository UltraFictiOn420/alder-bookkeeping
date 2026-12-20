from .test_kernel import Case
from alder.core import Problem
from alder.commerce import latest, allocate
from alder.service import ledger

ITEMS=[dict(qty="2.50",price="30.00",discount="10",item="Design",code="4100"),
       dict(qty="1",price="8.50",discount="0",item="Print",code="4000")]
BASE=dict(kind="Invoice",day="2025-02-01",due="2025-03-01",ref="INV-01",memo="Customer order",items=ITEMS,
          currency="CAD",tax="Outside scope",evidence="Demonstration")


class Commerce(Case):
    def setUp(self):
        super().setUp()
        self.customer=self.do("contact",kind="Customer",name="Blue",address="12 Avenue")["event"]
        self.inv=dict(BASE,contact=self.customer)
        self.quote=dict(self.inv,kind="Quote",expires="2025-02-20",ref="Q-1")

    def test_conversion_once(self):
        key=self.do("order",**self.quote)["event"]
        self.assertEqual(ledger(self.c),[])
        self.assertRaises(Problem,self.do,"issue",**dict(self.inv,order=key,items=ITEMS[1:]))
        inv=self.do("issue",order=key,**self.inv)["event"]
        self.check("1100",7600)
        self.check("4000",-850)
        self.check("4100",-6750)
        self.assertRaises(Problem,self.do,"issue",**dict(self.inv,order=key,ref="INV-02"))
        self.do("credit",id=inv,day="2025-02-03",ref="CN",memo="Full return")
        self.check("1100",0)
        self.check("4100",0)
        self.check("4000",0)

    def test_closed_order(self):
        key=self.do("order",**self.quote)["event"]
        self.assertRaises(Problem,self.do,"issue",**dict(self.inv,order=key,day="2025-02-21"))
        self.do("cancelOrder",id=key,day="2025-02-01",reason="Changed scope")
        self.assertRaises(Problem,self.do,"issue",**dict(self.inv,order=key))
        self.assertFalse(ledger(self.c))

    def test_contact_versions(self):
        event=self.do("issue",**self.inv)["event"]
        self.do("changeContact",id=self.customer,contactVersion=self.customer,address="New road",change="Moved")
        self.assertEqual(latest(self.c,self.c.get(self.customer,"Customer"))["data"]["address"],"New road")
        self.assertEqual(self.c.get(event,"Invoice")["data"]["address"],"12 Avenue")
        self.assertRaises(Problem,self.do,"changeContact",id=self.customer,contactVersion=self.customer,change="Old form")

    def test_item_controls(self):
        for values in [dict(price="-1"),dict(qty="0"),dict(discount="100"),dict(code="1100"),dict(qty=".01")]:
            self.assertRaises(Problem,self.do,"issue",**dict(self.inv,items=[dict(ITEMS[0],**values)]))
        for x in (11,12,13,99,270):
            self.assertEqual(sum(n for _,n in allocate([dict(net=1,code="A")]*3,-x,None)),-x)

    def test_supplier_order(self):
        vendor=self.do("contact",kind="Supplier",name="Green")["event"]
        bill=dict(self.inv,kind="Bill",contact=vendor,items=[dict(ITEMS[0],code="5100"),dict(ITEMS[1],code="5200")])
        key=self.do("order",**dict(bill,kind="Purchase order",expires=bill["due"],ref="PO-23"))["event"]
        self.do("issue",order=key,**bill)
        self.check("2000",-7600)
        self.check("5100",6750)
        self.check("5200",850)

    def test_transfer(self):
        self.do("account",code="1099",name="Reserve",kind="Asset",control="bank")
        p=dict(ref="TR-1",day="2025-02-21",memo="Move to reserve",fee="2.75",feeCode="5100",fromBank="1000",toBank="1099",amount="200")
        self.assertRaises(Problem,self.do,"transfer",**dict(p,toBank="1000"))
        self.do("transfer",**p)
        self.check("1000",-20275)
        self.check("1099",20000)
        self.check("5100",275)

