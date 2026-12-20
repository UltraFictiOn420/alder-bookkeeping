from .test_kernel import Case
from alder.core import Problem
from alder.reports import projections

class Operations(Case):
    def op(self,action,ref,amount="100",**p):
        return self.do(action,**{**dict(ref=ref,amount=amount,bank="1000",day="2025-01-01",name="Studio"),**p})["event"]

    def test_inventory(self):
        self.op("receive","a","20",sku="s",units=2)
        self.op("receive","b","10",sku="s",units=2)
        self.op("consume","c",sku="s",units=3)
        self.check("1200",750)
        self.check("5000",2250)
        self.assertRaises(Problem,self.op,"consume","d",sku="s",units=2)
        self.op("consume","e",sku="s",units=1)
        self.check("1200",0)

    def test_asset(self):
        asset = self.op("asset","a",residual="1.01",months="3")
        for m in range(1,4):
            date=f"2025-0{m}-15"
            self.op("depreciate",str(m),day=date,id=asset)
            self.assertRaises(Problem,self.op,"depreciate",str(m)+"2",day=date,id=asset)
        self.check("1590",-9899)
        self.assertEqual(projections(self.c,"2025-01-01","2025-04-01")["reports"]["Fixed asset register"]["rows"][0][-1],101)

    def test_loan(self):
        loan=self.op("borrow","a","1000")
        self.op("repay","p",interest="10",id=loan)
        self.check("2300",-90000)
        self.check("5700",1000)
        self.check("1000",89000)
        self.assertRaises(Problem,self.op,"repay","p2","901",id=loan)

    def test_payroll(self):
        self.op("payroll","s",employee={"CPP":"5","Federal":"10"},employer={"CPP":"5"})
        self.check("1000",-8500)
        self.check("2200",-2000)
        self.assertRaises(Problem,self.op,"payroll","us",employee={"Medicare":"5"})
        self.op("remit","tax","20")
        self.check("2200",0)
        self.op("budget","salary","110",code="5500")
        self.assertEqual(projections(self.c,"2025-01-01","2025-01-31")["reports"]["Budget vs actual"]["rows"][0][-1],-1000)

