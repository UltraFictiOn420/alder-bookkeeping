from .test_kernel import Case, OPEN, BASE
import base64
from alder.core import Problem,Book
from alder.workflow import download

class Workflow(Case):
    def test_file(self):
        j=self.do("journal",**OPEN)["journal"]
        raw=base64.b64encode(b"%PDF-1.4 sample").decode()
        f=self.do("upload",name="proof.pdf",category="Invoice",journal=j,bytes=raw)
        self.assertEqual(download(self.c,dict(id=f["event"]))["bytes"],raw)
        other=self.do("create",**BASE)["book"]
        self.assertRaises(Problem,download,Book(self.db,1,other),dict(id=f["event"]))
        self.assertRaises(Problem,self.do,"upload",name="a.html",category="Receipt",journal=j,bytes=raw)
        self.do("upload",name="proof.pdf",category="Invoice",journal=j,bytes=raw)
        self.assertEqual(self.c.events("File")[-1]["data"]["version"],2)

    def test_review(self):
        j=self.do("journal",**OPEN)["journal"]
        self.assertRaises(Problem,self.do,"review",id=j,note="own")
        self.do("member",name="reader",role="Reviewer")
        self.do("review",uid=2,id=j,note="ok")
        t=self.do("task",name="Check invoices",day="2025-06-30")["event"]
        self.do("complete",id=t,note="checked")
        self.assertRaises(Problem,self.do,"complete",id=t,note="duplicate")

