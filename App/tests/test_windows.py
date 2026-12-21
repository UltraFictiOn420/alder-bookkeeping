"""Paging, date controls, access and invalidation for large companies."""
from .test_kernel import Case
from alder.core import Book,Problem,transaction
from alder.service import trial
from alder.windows import window


class Paging(Case):
    def test_pages(self):
        with transaction(self.db):
            for i in range(110):
                self.c.post("2025-03-01","Desk "+str(i),"Journal",[("1000",25),("4100",-25)])
            self.c.post("2025-04-02","Later","Journal",[("1000",400),("4100",-400)])
            self.c.audit("Employee","PRIVATE")
            self.db.execute("INSERT INTO members(book,actor,role) VALUES(?,2,'Viewer')",(self.book,))
        p=dict(start="2025-03-01",end="2025-03-31",mode="ledger",direction="asc")
        first=window(self.c,p)
        self.assertEqual(first["income"],2750)
        self.assertEqual(first["bank"],trial(self.c,p["end"])["1000"])
        self.assertEqual(first["debit"],first["credit"])
        p["revision"]=first["revision"]
        second=window(self.c,dict(p,page=2))
        third=window(self.c,dict(p,page=3))
        self.assertFalse(third["more"])
        self.assertEqual(len(third["rows"]),20)
        all_rows=first["rows"]+second["rows"]+third["rows"]
        self.assertEqual(len(set((r["journal"],r["code"]) for r in all_rows)),220)
        self.assertEqual(window(self.c,dict(p,direction="desc"))["rows"],all_rows[::-1][:100])
        self.assertEqual(len(window(self.c,dict(p,term="Desk 108"))["rows"]),2)
        self.assertEqual(len(window(self.c,dict(p,mode="audit",term="PRIVATE"))["rows"]),1)
        self.assertEqual(window(Book(self.db,2,self.book),dict(p,mode="audit",term="PRIVATE"))["rows"],[])
        self.assertRaises(Problem,window,self.c,dict(p,direction="unsupported"))
        self.c.audit("New account","Refresh")
        self.assertRaises(Problem,window,self.c,dict(p,page=2))
