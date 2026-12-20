"""Statutory test cases. The first two pairs use T4127 Appendix 1, scenario 1."""
from copy import deepcopy
import json
from alder import canada,rates
from alder.core import Problem,Book
from alder.workflow import snapshot
from .test_kernel import Case
from .test_staff import PERSON

ELECTION=dict(regionClaim=None,federalClaim=None,additionalTax=0,cppExempt=False,eiExempt=False,onDependants=0)
OPENING=dict(pensionable=0,insurable=0,cpp=0,cpp2=0,ei=0,firmEI=0)
CONFIG=dict(day="2026-01-01",cppStatus="Standard",eiStatus="Standard",periods="26",checked="yes")


class Tax(Case):
    def setUp(self):
        super().setUp()
        self.person=self.do("employee",**dict(PERSON,basis="Salary",rate="52000"))["event"]
        self.setup=self.do("taxSetup",id=self.person,**CONFIG)["event"]
        self.row=dict(id=self.person,version=self.person,calc="cra",setupVersion=self.setup)
        self.batch=dict(day="2026-07-08",start="2026-06-23",end="2026-07-06",staff=[self.row],bank="1000",ref="Pay 1",verified="yes")

    def test_cra_appendix(self):
        for ed,prior,paid,cpp,cpp2,f5 in [("122",7140000,410074,12971,4000,6180),("124",7560000,419598,1302,12400,12626)]:
            emp,firm,info=canada.regular(rates.BASE[ed],"ON",24,420000,ELECTION,dict(OPENING,cpp=paid,pensionable=prior))
            self.assertEqual((emp["CPP"],emp["CPP2"]),(cpp,cpp2))
            self.assertEqual((firm["CPP"],firm["CPP2"]),(cpp,cpp2))
            self.assertEqual(info["enhancedCPP"],f5)

    def test_versions_and_posting(self):
        self.do("payRun",**self.batch)
        self.check("1000",-161473)
        self.check("2200",-(38527+15663))
        d=self.c.events("Pay detail")[0]["data"]
        self.assertEqual(d["cra"]["edition"],123)
        self.assertEqual([d["employee"][k] for k in ("CPP","CPP2","EI","Federal","Provincial")],[11099,0,3260,16323,7845])
        later=dict(self.batch,day="2026-07-22",start="2026-07-07",end="2026-07-20",ref="Pay 2")
        self.do("payRun",**later)
        self.assertEqual(self.c.events("Pay detail")[-1]["data"]["cra"]["prior"]["cpp"],11099)
        self.assertRaises(Problem,self.do,"payRun",**dict(later,start="2026-01-01",end="2026-01-10",day="2026-01-16",ref="Bad"))
        self.do("cancelRun",id=self.c.events("Payroll")[-1]["id"],day="2026-07-22",ref="Fix",reason="Incorrect")
        self.do("payRun",**dict(later,ref="Pay 3"))
        self.assertEqual(self.c.events("Pay detail")[-1]["data"]["cra"]["prior"]["cpp"],11099)

    def test_eligibility(self):
        for key,val in [("adjustment","1"),("otherPay","1"),("employee",{"Federal":"1"}),("setupVersion",123456)]:
            self.assertRaises(Problem,self.do,"payRun",**dict(self.batch,staff=[dict(self.row,**{key:val})]))
        self.assertRaises(Problem,self.do,"taxSetup",id=self.person,**dict(CONFIG,periods="52"))
        self.assertRaises(Problem,self.do,"taxSetup",id=self.person,**dict(CONFIG,day="2028-01-01"))
        self.assertRaises(Problem,canada.regular,rates.BASE["122"],"QC",26,200000,ELECTION,OPENING)
        self.assertRaises(Problem,self.do,"payRun",**dict(self.batch,day="2027-01-04"))
        self.assertEqual(self.c.events("Pay detail"),[])

    def test_coverage(self):
        for date,edition in [("2026-01-01",122),("2026-06-30",122),("2026-07-01",123),("2026-12-31",123),("2027-01-01",124)]:
            tables,stamp,_=rates.select([],date)
            self.assertEqual(tables["edition"],edition)
            self.assertEqual(rates.validate(tables),tables)
            for region in set(tables["tax"])-{"CA"}:
                for pay in (1,70000,120000,200000,850000,1500000,4000000):
                    a,b,x=canada.regular(tables,region,26,pay,ELECTION,OPENING)
                    self.assertTrue(all(type(v) is int and v>=0 for v in a.values()))
                    self.assertGreater(pay,sum(a.values())-1)
                    self.assertEqual(b["CPP"],a["CPP"])

    def test_limits_and_elections(self):
        t=rates.BASE["123"]
        emp,firm,info=canada.regular(t,"AB",26,200000,dict(ELECTION,additionalTax=1000),dict(OPENING,pensionable=8500000,cpp=423045,cpp2=41600,ei=112307,firmEI=157230))
        self.assertEqual(sum(firm.values()),0)
        self.assertEqual(info["enhancedCPP"],0)
        self.assertEqual(emp["CPP2"]+emp["EI"],0)
        a,b,x=canada.regular(t,"AB",26,200000,dict(ELECTION,cppExempt=True,eiExempt=True,regionClaim=0,federalClaim=0),OPENING,2000)
        self.assertEqual(sum(b.values()),0)
        self.assertEqual(x["pensionable"],0)
        self.assertEqual(x["annualTaxable"],5252000)
        self.assertEqual(x["federalClaim"],0)

    def test_switch_period_and_ledger_visibility(self):
        self.do("member",name="reader",role="Bookkeeper")
        c=Book(self.db,2,self.book)
        r=snapshot(c,dict(start="2026-01-01",end="2026-12-31"))
        self.assertNotIn("Payroll tax setup",json.dumps(r))
        self.assertNotIn("Canadian deductions",r["reports"])
        self.assertRaises(Problem,self.do,"taxSetup",2,id=self.person,**CONFIG)
        self.assertRaises(Problem,self.do,"ratePreference",2,enabled="yes")

    def test_import_install_history(self):
        file=rates.stage(self.c,dict(action="rateExport",edition="123"))
        file["rates"]["amounts"]["AB"]+=1
        self.assertRaises(Problem,rates.decode,json.dumps(file),"123")
        file["hash"]=rates.fingerprint(file["rates"])
        check=rates.stage(self.c,dict(action="rateImport",content=json.dumps(file),edition="123"))
        self.assertEqual(len(check["changes"]),1)
        save=dict(confirm="yes",previous=check["previous"],token=check["token"],hash=check["hash"])
        self.assertRaises(Problem,self.do,"installRates",**dict(save,confirm="no"))
        self.do("installRates",**save)
        self.assertRaises(Problem,self.do,"installRates",**save)
        self.assertEqual(rates.select(self.c.events(),"2026-08-01")[0]["amounts"]["AB"],22770)
        self.assertEqual(rates.select(self.c.events(),"2026-05-01")[0]["amounts"]["AB"],22769)
        self.do("payRun",**self.batch)
        original=self.c.events("Pay detail")[0]["data"]["cra"]
        restore=rates.stage(self.c,dict(action="rateRestore",edition="123"))
        self.do("installRates",confirm="yes",previous=restore["previous"],token=restore["token"],hash=restore["hash"])
        self.assertEqual(self.c.events("Pay detail")[0]["data"]["cra"],original)
        self.assertNotEqual(original["fingerprint"],rates.select(self.c.events(),"2026-08-01")[1])

    def test_csv_and_fail_closed(self):
        t=rates.BASE["123"]
        lines=[]
        for k,rows in t["tax"].items():
            for j,label in enumerate(["A","V","KP"]):
                lines.append((k if j==0 else "")+","+label+","+",".join(str(row[j]/10000) if j==1 else str(row[j]) for row in rows))
        self.assertEqual(rates.decode("\n".join(lines),"123"),t)
        bad=deepcopy(t)
        bad["tax"]["AB"][1][1]=2000
        self.assertRaises(Problem,rates.validate,bad)
        self.assertRaises(Problem,rates.decode,"<title>125th edition effective July 1, 2027</title>","124")
        self.assertRaises(Problem,rates.safe_url,"http://www.canada.ca")
        self.assertRaises(Problem,rates.safe_url,"https://example.org/foo")
        self.assertRaises(Problem,rates.decode,"not an official update","122")

