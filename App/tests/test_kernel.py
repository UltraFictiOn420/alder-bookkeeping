import tempfile
import unittest
import secrets
import sqlite3
from pathlib import Path

from alder.core import Book, Problem, db_open, init, money, transaction
from alder.service import command, trial, list_books, ledger
from alder.identity import current, login, password, otp, valid_tick

BASE = dict(name="Alder test",country="CA",region="AB",currency="CAD",framework="ASPE",fiscal="1",structure="Corporation")
OPEN = dict(kind="Opening",day="2025-03-01",memo="Founder",lines=[dict(code="1000",debit="1000"),dict(code="3000",credit="1000")])


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"books.db"
        init(self.path)
        self.db = db_open(self.path)
        self.addCleanup(self.db.close)
        self.db.execute("INSERT INTO users(name,password) VALUES('tester','disabled'),('reader','disabled')")
        self.book = self.do("create",**BASE)["book"]

    def do(self,action,uid=1,**d):
        # A normal test client obtains the same review as the UI. Bare command
        # and stale confirmation requests are covered separately in test_phase_a.
        if action in ("yearclose","lock") and "reviewKey" not in d:
            from alder.closing import readiness
            review=readiness(Book(self.db,uid,d.get("book",self.book)),d["day"],action)
            d.update(reviewKey=review["reviewKey"],lastJournal=review["lastJournal"])
        return command(self.db,uid,dict({"action":action,"book":getattr(self,"book",0),"request":secrets.token_hex(12)},**d))

    @property
    def c(self):
        return Book(self.db,1,self.book)

    def check(self,code,expected):
        self.assertEqual(trial(self.c)[code],expected)


class Kernel(Case):
    def test_post_reverse(self):
        j = self.do("journal",**OPEN)["journal"]
        self.check("1000",100000)
        self.do("reverse",id=j,day="2025-03-02",memo="Correction")
        self.check("1000",0)
        self.assertEqual(trial(self.c,"2025-03-01")["1000"],100000)
        self.assertRaises(Problem,self.do,"reverse",id=j,day="2025-03-03",memo="Again")
        self.assertEqual(len(ledger(self.c)),4)

    def test_no_floats(self):
        for bad in ("1.111","1e2","-1","NaN",1.1,True,"", "0", "10000000000"):
            self.assertRaises(Problem,money,bad)
        self.assertEqual(money("0.10")+money("0.20"),30)

    def test_rollback(self):
        for code in ["3000","9999","1100","1000"]:
            p = {**OPEN,"lines":[dict(code="1000",debit="5"),dict(code=code,credit="4" if code=="3000" else "5")]}
            self.assertRaises(Problem,self.do,"journal",**p)
        self.assertEqual(ledger(self.c),[])

    def test_db_guards(self):
        self.do("journal",**OPEN)
        for statement in ["DELETE FROM lines","UPDATE lines SET amount=1","DELETE FROM journals",
                          "UPDATE journals SET memo='x'","UPDATE audit SET actor=2",
                          "INSERT INTO lines(book,journal,code,amount) VALUES(1,1,'3000',10)"]:
            self.assertRaises(sqlite3.IntegrityError,self.db.execute,statement)
        with self.assertRaises(sqlite3.IntegrityError), transaction(self.db):
            self.db.execute("INSERT INTO journals(book,day,kind,memo,actor,stamp) VALUES(1,'2025-01-01','x','x',1,'x')")
            self.db.execute("INSERT INTO lines(book,journal,code,amount) VALUES(1,2,'1000',1),(1,2,'3000',-2)")
            self.db.execute("UPDATE journals SET sealed=1 WHERE id=2")
        self.assertEqual(len(ledger(self.c)),2)

    def test_period_and_replay(self):
        key = secrets.token_hex(8)
        self.assertEqual(self.do("journal",request=key,**OPEN),self.do("journal",request=key,**OPEN))
        self.assertRaises(Problem,self.do,"journal",request=key,**{**OPEN,"memo":"changed"})
        self.do("lock",day="2025-03-01",confirm="LOCK")
        self.assertRaises(Problem,self.do,"journal",**OPEN)
        self.assertRaises(Problem,self.do,"lock",day="2025-02-28",confirm="LOCK")
        self.check("1000",100000)

    def test_privacy(self):
        self.assertEqual(list_books(self.db,2),[])
        self.assertRaises(Problem,Book,self.db,2,self.book)
        self.do("member",name="reader",role="Viewer")
        self.assertRaises(Problem,self.do,"journal",2,**OPEN)
        self.do("member",name="reader",role="Bookkeeper")
        self.do("journal",2,**OPEN)
        self.assertRaises(Problem,self.do,"lock",2,day="2025-03-01",confirm="LOCK")
        self.do("member",name="reader",role="Remove")
        self.assertRaises(Problem,Book,self.db,2,self.book)

    def test_identity(self):
        p = dict(name="tester",password="fictional-secret")
        self.db.execute("UPDATE users SET password=? WHERE id=1",(password(p),))
        token = login(self.db,p)
        self.assertEqual(current(self.db,token)["id"],1)
        self.assertRaises(Problem,login,self.db,p,True)
        self.assertRaises(Problem,login,self.db,{**p,"password":"wrong passphrase"})
        self.assertEqual(otp("GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ",1),"287082")

