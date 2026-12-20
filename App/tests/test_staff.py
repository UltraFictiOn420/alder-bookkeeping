import base64
import json
from .test_kernel import Case, BASE
from alder.core import Book,Problem
from alder.workflow import snapshot,download
from alder.service import trial

PERSON=dict(code="E-100",first="Ada",last="North",phone="780-555-0101",hire="2025-01-01",status="Active",basis="Hourly",
            rate="20",cycle="Biweekly",category="Full-time",method="Direct deposit",region="AB",otRate="30",
            openingVacation="8",openingSick="4",vacationCredit="2",sickCredit="1",govLast="1234",bankLast="5678")
PERIOD=dict(start="2025-03-01",end="2025-03-14",day="2025-03-16",ref="P-1",bank="1000",verified="yes")
DATES=dict(start="2025-01-01",end="2025-12-31")


class People(Case):
    def setUp(self):
        super().setUp()
        self.emp=self.do("employee",**PERSON)["event"]
        self.staff=[dict(id=self.emp,version=self.emp,employee={"CPP":"10","Federal":"15"},employer={"CPP":"10"})]

    def record(self):
        return self.do("hours",id=self.emp,day="2025-03-02",regular="7.50",overtime="1.25",vacation="2")["event"]

    def approved(self):
        ident=self.record()
        self.do("timeDecision",id=ident,decision="Approved")
        return ident

    def test_paystub(self):
        t=self.record()
        self.assertRaises(Problem,self.do,"payRun",staff=self.staff,**PERIOD)
        self.do("timeDecision",id=t,decision="Approved")
        r=self.do("payRun",staff=self.staff,**PERIOD)
        self.check("5500",22750)
        self.check("5510",1000)
        self.check("1000",-20250)
        self.check("2200",-3500)
        s=snapshot(self.c,DATES)
        self.assertEqual(s["staff"][0]["vacationBalance"],800)
        self.assertEqual(s["staff"][0]["sickBalance"],500)
        self.assertEqual(s["timeRows"][0]["status"],"Paid")
        self.assertEqual(s["reports"]["Employee year to date"]["rows"][0][-1],20250)
        self.assertRaises(Problem,self.do,"payRun",staff=self.staff,**{**PERIOD,"ref":"P-2"})
        self.do("cancelRun",id=r["event"],day="2025-03-20",ref="V-1",reason="Returned payment")
        self.check("5500",0)
        self.assertEqual(snapshot(self.c,DATES)["timeRows"][0]["status"],"Approved")
        self.assertEqual(snapshot(self.c,{**DATES,"end":"2025-03-17"})["reports"]["Employee year to date"]["rows"][0][-1],20250)
        self.assertEqual(snapshot(self.c,DATES)["reports"]["Employee year to date"]["rows"][0][-1],0)

    def test_private(self):
        self.approved()
        self.do("payRun",staff=self.staff,**PERIOD)
        f=self.do("personnelFile",name="onboarding.pdf",bytes=base64.b64encode(b"%PDF-test").decode(),category="Hiring",id=self.emp)["event"]
        self.do("member",name="reader",role="Bookkeeper")
        user=Book(self.db,2,self.book)
        s=json.dumps(snapshot(user,DATES))
        for secret in ("Ada North","780-555-0101","onboarding.pdf","E-100","Payroll components"):
            self.assertNotIn(secret,s)
        self.assertRaises(Problem,download,user,dict(id=f))
        self.assertRaises(Problem,self.do,"employee",2,**PERSON)
        self.do("staffGrant",user=2,enabled=True)
        self.assertEqual(download(user,dict(id=f))["name"],"onboarding.pdf")
        self.do("member",name="reader",role="Viewer")
        self.assertFalse(snapshot(Book(self.db,2,self.book),DATES)["staffAccess"])
        self.assertRaises(Problem,self.do,"staffGrant",user=2,enabled=True)
        self.do("member",name="reader",role="Bookkeeper")
        self.assertFalse(snapshot(Book(self.db,2,self.book),DATES)["staffAccess"])

    def test_private_validation(self):
        for key,value in [("bankLast","12345"),("govLast","123456789"),("region","NC"),("hire","2025-02-30")]:
            self.assertRaises(Problem,self.do,"employee",**{**PERSON,"code":"E101",key:value})
        self.assertRaises(Problem,self.do,"employee",**PERSON)
        self.assertRaises(Problem,self.do,"leave",id=self.emp,bank="sick",day="2025-01-01",hours="-5",note="Test")
        self.assertRaises(Problem,self.do,"hours",id=self.emp,day="2025-03-05",regular="24",overtime="1")
        other=self.do("create",**BASE)["book"]
        self.assertRaises(Problem,self.do,"hours",id=self.emp,book=other,day="2025-03-01",regular="8")
        self.assertRaises(Problem,self.do,"payRun",staff=self.staff,book=other,**PERIOD)

    def test_revision(self):
        self.approved()
        new=self.do("employee",**{**PERSON,"rate":"22","effectiveFrom":"2025-03-01","change":"Raise","id":self.emp,"version":self.emp})["event"]
        self.assertRaises(Problem,self.do,"payRun",staff=self.staff,**PERIOD)
        self.staff[0]["version"]=new
        self.do("payRun",staff=self.staff,**PERIOD)
        self.check("5500",24650)
        self.assertRaises(Problem,self.do,"employee",**{**PERSON,"change":"Stale","id":self.emp,"version":self.emp})

    def test_withdraw_time(self):
        t=self.approved()
        self.do("withdrawTime",id=t,note="Incorrect overtime")
        new=self.approved()
        self.assertNotEqual(t,new)
        self.assertRaises(Problem,self.do,"withdrawTime",id=t,note="Second attempt")
        self.do("payRun",staff=self.staff,**PERIOD)
        self.assertRaises(Problem,self.do,"withdrawTime",id=new,note="Already paid")
        self.check("5500",22750)

    def test_multi(self):
        self.approved()
        b=self.do("employee",**{**PERSON,"first":"Lee","code":"E-102","basis":"Salary","rate":"52000"})["event"]
        self.staff.append(dict(id=b,version=b,employee={"Medicare":"1"}))
        self.assertRaises(Problem,self.do,"payRun",staff=self.staff,**PERIOD)
        self.assertEqual(self.c.events("Pay detail"),[])
        self.staff[-1]["employee"]={}
        self.do("payRun",staff=self.staff,**PERIOD)
        self.check("5500",222750)
        self.assertEqual(len(self.c.events("Pay detail")),2)

    def test_us(self):
        self.book=self.do("create",**{**BASE,"country":"US","currency":"USD","framework":"US GAAP","region":"NY"})["book"]
        emp=self.do("employee",**{**PERSON,"region":"NY","basis":"Salary","rate":"60000","cycle":"Monthly"})["event"]
        self.do("payRun",staff=[dict(id=emp,version=emp,employee={"Social Security":"100","Medicare":"75"})],**dict(PERIOD,end="2025-03-31",day="2025-04-01"))
        self.check("1000",-482500)
        self.assertEqual(len(self.c.events("Pay detail")),1)

