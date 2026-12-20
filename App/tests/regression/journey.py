"""Exercise period history, lock review and old-file recovery in Chrome."""
import json, secrets, subprocess, sys, threading
from pathlib import Path
from pypdf import PdfReader
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from tests.test_safeguards import Controls, MARCH
from alder.http import server
from alder.identity import password
from alder.service import ledger
from alder.workflow import snapshot


def exercise():
    c=Controls()
    c.setUp()
    try:
        secret=secrets.token_hex(16)
        c.db.execute("UPDATE users SET password=? WHERE name='tester'",(password({"password":secret}),))
        from tests.test_kernel import BASE
        from alder.core import Book,transaction,decimal_text
        from alder.banking import banking
        from alder.alberta import begin
        from datetime import date
        customer=c.do("contact",kind="Customer",name="Terms",terms="Net 15")["event"]
        large=c.do("create",**dict(BASE,name="Many deposits"))["book"]
        with transaction(c.db):
            company=Book(c.db,1,large)
            for i in range(501):
                company.post("2025-03-01","Board "+str(i),"Journal",[("1000",10000),("4100",-10000)])
                company.event("Bank row","2025-03-01",dict(bank="1000",amount=10000,memo="Deposit",reference="1000/R"+str(i)),"1000/R"+str(i))
            ref=begin(c.db,1,"Heating & plumbing",date.today())["book"]
            ex=Book(c.db,1,ref).events("Month exercise")[0]["data"]
        split=c.do("create",**dict(BASE,name="Processor example"))["book"]
        for part in ("40","60"):
            c.do("journal",book=split,kind="Journal",memo="Board fee",day="2025-04-02",lines=[dict(code="1000",debit=part),dict(code="4100",credit=part)])
        c.do("import",book=split,bank="1000",csv="date,description,amount,reference\n2025-04-03,Settlement,97,CARDS")
        with server(c.path,0) as http:
            thread=threading.Thread(target=http.serve_forever,daemon=True)
            thread.start()
            try:
                cfg=dict(url=f"http://127.0.0.1:{http.server_port}/",secret=secret,customer=customer,large=large,split=split,
                    end=ex["end"],target=decimal_text(ex["target"]),shot=sys.argv[1] if len(sys.argv)>1 else "")
                subprocess.run(["node",str(here/"journey.cjs")],input=json.dumps(cfg),text=True,check=True,timeout=135)
            finally:
                http.shutdown()
                thread.join()
        from alder.service import trial
        assert trial(Book(c.db,1,split))["1000"]==9700
    finally:
        c.doCleanups()


if __name__=="__main__":
    exercise()
