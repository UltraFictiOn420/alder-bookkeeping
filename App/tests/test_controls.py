import base64
import concurrent.futures
from contextlib import closing
import io
import json
import secrets
import tempfile
import threading
import time
import unittest
from pathlib import Path

from .test_kernel import Case, OPEN, BASE
from alder.closing import combine
from alder.core import Book, Problem, db_open, init, rows, transaction
from alder.service import trial, command, ledger
from alder.http import application
from alder.identity import otp
from alder.reports import projections
from run import verify, copy_checked


class Controls(Case):
    def test_paired_advance(self):
        self.do("journal",**OPEN)
        other=self.do("create",**{**BASE,"name":"Cedar Ltd."})["book"]
        self.do("advance",other=other,amount="230",day="2025-04-05",ref="GROUP-1",memo="Current account")
        self.check("1000",77000)
        self.check("1150",23000)
        company=Book(self.db,1,other)
        self.assertEqual(trial(company)["2050"],-23000)
        result=combine(self.c,dict(other=other,end="2025-04-30"))
        self.assertEqual(result["eliminated"],23000)
        self.assertEqual({x[0]:x[-1] for x in result["rows"]},{"1000":100000,"3000":-100000,"1150":0,"2050":0})
        self.do("lock",book=other,day="2025-04-30",confirm="LOCK")
        self.assertRaises(Problem,self.do,"advance",other=other,amount="15",day="2025-04-06",ref="GROUP-2",memo="Blocked")
        self.check("1000",77000)
        self.assertEqual(len(ledger(self.c)),4)
        private=self.do("practice")["book"]
        self.assertRaises(Problem,combine,self.c,dict(other=private,end="2025-12-31"))

    def test_close(self):
        self.do("journal",**OPEN)
        self.do("journal",day="2025-05-01",kind="Journal",memo="Services",lines=[
            dict(code="1000",debit="500"),dict(code="4100",credit="700"),dict(code="5100",debit="200")])
        self.assertRaises(Problem,self.do,"yearclose",day="2025-04-30",confirm="CLOSE")
        self.do("yearclose",day="2025-12-31",confirm="CLOSE")
        self.check("3100",-50000)
        self.check("4100",0)
        s=projections(self.c,"2025-01-01","2025-12-31")["stats"]
        self.assertEqual(s["equity"],150000)
        self.assertEqual(s["profit"],50000)
        self.assertRaises(Problem,self.do,"journal",**OPEN)

    def test_restore(self):
        self.do("journal",**OPEN)
        self.db.execute("INSERT INTO sessions VALUES('fake',1,9999999999)")
        backup=self.path.with_name("backup.sqlite3")
        dest=self.path.with_name("restore.sqlite3")
        copy_checked(self.path,backup)
        copy_checked(backup,dest)
        with closing(db_open(dest)) as d:
            verify(d)
            self.assertEqual(trial(Book(d,1,1)),trial(self.c))
            self.assertFalse(rows(d,"SELECT * FROM sessions"))
        self.assertRaises(Problem,copy_checked,backup,dest)

    def test_concurrent_payment(self):
        customer=self.do("contact",name="Fir",kind="Customer")["event"]
        invoice=self.do("issue",kind="Invoice",ref="S1",contact=customer,day="2025-09-01",due="2025-09-30",code="4000",
                        memo="Work",amount="100",tax="Outside scope",evidence="Test")["event"]
        gate=threading.Barrier(2)
        def attempt(ref):
            with closing(db_open(self.path)) as d:
                gate.wait(5)
                try:
                    command(d,1,dict(action="settle",book=self.book,id=invoice,ref=ref,request=secrets.token_hex(12),
                                     day="2025-09-10",bank="1000",amount="80"))
                    return True
                except Problem:
                    return False
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(attempt,["A","B"])),1)
        self.check("1100",2000)


class HTTP(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"test.sqlite3"
        init(self.path)
        self.app=application(self.path,8765)
        self.cookie=""
        self.p=dict(name="dana",password="Temporary1-for-testing")
        self.request("setup",**self.p)

    def request(self,action,expected=200,origin="http://127.0.0.1:8765",**d):
        body=json.dumps({"action":action,"request":secrets.token_hex(16),**d}).encode()
        env=dict(HTTP_HOST="127.0.0.1:8765",PATH_INFO="/api",REQUEST_METHOD="POST",HTTP_ORIGIN=origin,
                 CONTENT_TYPE="application/json",HTTP_X_ALDER="1",CONTENT_LENGTH=str(len(body)),HTTP_COOKIE=self.cookie)
        env["wsgi.input"]=io.BytesIO(body)
        result={}
        def callback(status,headers):
            result.update(status=int(status[:3]),headers=dict(headers))
        data=json.loads(self.app(env,callback)[0])
        self.assertEqual(result["status"],expected,data)
        self.assertIn("frame-ancestors 'none'",result["headers"]["Content-Security-Policy"])
        if "Set-Cookie" in result["headers"]:
            value=result["headers"]["Set-Cookie"]
            self.assertIn("HttpOnly",value)
            self.assertIn("SameSite=Strict",value)
            self.cookie=value.split(";")[0]
        return data

    def test_security(self):
        self.request("create",403,origin="http://untrusted.example",**BASE)
        self.request("setup",403,**self.p)
        self.request("logout")
        self.request("create",401,**BASE)
        for i in range(8):
            self.request("login",401,name="nobody",password="invalid-fixture")
        self.request("login",429,name="nobody",password="invalid-fixture")

    def test_preview_and_stale(self):
        b=self.request("create",**BASE)["book"]
        p=dict(action="journal",request=secrets.token_hex(12),book=b,**OPEN)
        result=self.request("simulate",command=p)
        self.assertEqual(result["revision"],0)
        self.assertEqual(len(result["lines"]),2)
        self.assertFalse(self.request("state",book=b,start="2025-01-01",end="2025-12-31")["lines"])
        self.request("journal",book=b,**OPEN)
        self.request("journal",409,book=b,revision=0,**OPEN)

    def test_mfa(self):
        secret=self.request("secret")["secret"]
        tick=int(time.time())//30
        self.request("mfa",secret=secret,otp=otp(secret,tick),**self.p)
        self.assertFalse(self.request("session")["user"])
        self.request("login",401,otp=otp(secret,tick),**self.p)
        self.request("login",otp=otp(secret,tick+1),**self.p)
        self.assertTrue(self.request("session")["user"]["protected"])

