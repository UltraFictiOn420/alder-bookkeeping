"""Transfer rehearsal, backup, isolation and adversarial input tests."""
from contextlib import closing
from .test_kernel import Case,OPEN
from alder.core import Book,Problem,db_open,transaction
from alder import transfer,sage_files
from alder.service import trial
from alder.workflow import snapshot
from run import verify

class Migration(Case):
    def setUp(self):
        super().setUp()
        self.data=dict(files=sage_files.examples(),region="AB",cutoff="2026-11-30",name="Workshop")
    def call(self,action,user=1,**kwargs):
        with transaction(self.db):
            return transfer.request(self.db,user,dict(self.data,action=action,**kwargs))
    def apply(self):
        q=self.call("transferCheck")
        return self.call("transferApply",token=q["token"],verified="yes")
    def test_balance_and_use(self):
        self.do("journal",**OPEN)
        prior=trial(self.c)
        q=self.call("transferCheck")
        self.assertEqual(q["debit"],907000)
        self.assertTrue(all(a==b for _,a,b in q["checks"]))
        self.assertEqual(self.db.execute("SELECT count(*) FROM books").fetchone()[0],1)
        result=self.apply()
        with closing(db_open(self.path.parent/result["backup"])) as backup:
            verify(backup)
            self.assertEqual(trial(Book(backup,1,self.book)),prior)
            self.assertEqual(backup.execute("SELECT count(*) FROM books").fetchone()[0],1)
        c=Book(self.db,1,result["book"])
        self.assertEqual(trial(c)["1000"],815000)
        view=snapshot(c,dict(start="2026-01-01",end="2026-12-31"))
        self.assertEqual(len(view["staff"]),2)
        self.assertEqual(len(view["documents"]),3)
        opening_rows=view["reports"]["Party statements"]["rows"]
        self.assertEqual({(row[1],row[2],row[5]) for row in opening_rows},{
            ("Opening invoice","2026-11-02",30000),("Opening invoice","2026-11-25",12000),
            ("Opening bill","2026-11-24",17500)})
        for k in ["arDifference","apDifference","taxDifference","inputDifference"]:self.assertEqual(view["stats"][k],0)
        self.assertRaises(Problem,self.call,"transferCheck",name="Renamed replay")
        self.assertRaises(Problem,self.call,"transferReport",user=2,book=c.id)
        self.assertRaises(Problem,self.do,"credit",book=c.id,id=c.events("Invoice")[0]["id"],day="2026-12-03",ref="X",memo="Blocked")
        for kind in ("Invoice","Bill"):
            self.do("settle",book=c.id,id=c.events(kind)[0]["id"],day="2026-12-03",bank="1000",ref=kind,amount="75")
        self.do("consume",book=c.id,name="Parts",day="2026-12-04",ref="USED",sku="BR-02",units="3")
        self.assertEqual(trial(c)["1200"],17500)
        self.assertEqual(trial(c)["1100"],34500)
        self.assertEqual(trial(c)["2000"],-10000)
        self.assertEqual(trial(self.c),prior)
        self.assertRaises(Problem,self.call,"transferUndo",book=c.id,confirm="UNDO")
        verify(self.db)
    def test_mask_archive_and_reapply(self):
        self.data["files"]=[dict(name="pay.csv",text='20001,1,Employees\n"A, B",,,,,,,,123456789,1960-01-01')]
        self.assertEqual(self.call("transferCheck")["pending"],1)
        book=self.apply()["book"]
        rec=self.call("transferReport",book=book)
        self.assertNotIn("123456789",str(rec))
        self.assertNotIn("1960-",str(rec))
        self.assertEqual(len(Book(self.db,1,book).events("Employee")),0)
        self.call("transferUndo",book=book,confirm="UNDO")
        self.assertRaises(Problem,Book,self.db,1,book)
        self.assertNotEqual(self.apply()["book"],book)
    def test_bad_schedules_are_atomic(self):
        for k,a,b in [("Trial balance","8150","8149"),("Open items","175","174"),("Stock balances","250","251"),
                ("Payroll history","1544","1500"),("Journal history","650","700"),("Employees","20001,1","20001,2"),
                ("Pay setup","27","-23"),("Customers","CAD","USD")]:
            with self.subTest(k=k):
                bad=[dict(x,text=x["text"].replace(a,b)) if x["name"]==k+".csv" else x for x in self.data["files"]]
                self.assertRaises(Problem,self.call,"transferCheck",files=bad)
        self.assertRaises(Problem,self.call,"transferCheck",files=self.data["files"]*2)
        self.assertRaises(Problem,self.call,"transferCheck",files=[dict(name="book.sai",text="not a CSV")])
        self.assertEqual(self.db.execute("SELECT count(*) FROM books").fetchone()[0],1)
        self.assertEqual(self.c.events(),[])
    def test_recheck_exact_inputs(self):
        token=self.call("transferCheck")["token"]
        self.assertRaises(Problem,self.call,"transferApply",token=token,verified="yes",name="A different company")
        self.assertRaises(Problem,self.call,"transferApply",token=token,verified="yes",mapping={"1020":"1010"})
        self.assertRaises(Problem,self.call,"transferApply",token=token)
        self.assertRaises(Problem,self.call,"transferCheck",mapping={"1020":"2000"})
        self.assertFalse(list(self.path.parent.glob("Before-Sage*")))
    def test_unknowns_dates_and_headings(self):
        self.assertEqual(sage_files.asdate("07/11/2025","mdy"),"2025-07-11")
        self.assertEqual(sage_files.asdate("07/11/2025","dmy"),"2025-11-07")
        self.assertRaises(Problem,sage_files.asdate,"07/11/2025")
        self.assertEqual(len(self.call("transferMap")["mapping"]),9)
        self.assertRaises(Problem,self.call,"transferMap",files=[{"name":"unknown.csv","text":"aa,bb\n1,2"}])
        self.assertEqual(self.call("transferCheck",files=self.data["files"][:6])["pending"],2)


