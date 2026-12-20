"""Two isolated Chrome profiles and a real loopback application, using disposable books."""
from pathlib import Path
import sys, subprocess, threading, secrets, json
from contextlib import closing

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from tests.test_phase_a import PhaseA, MARCH, APRIL, BYTES, DATES
from alder.core import Book, db_open
from alder.service import ledger, trial
from alder.identity import password
from alder.http import server
from alder.workflow import snapshot, download
from run import verify

def run():
    case=PhaseA()
    case.setUp()
    try:
        owner,clerk=secrets.token_hex(16),secrets.token_hex(16)
        for name,secret in (("tester",owner),("reader",clerk)):
            case.db.execute("UPDATE users SET password=? WHERE name=?",(password({"password":secret}),name))
        case.do("member",name="reader",role="Bookkeeper")
        bill,example=case.paid_bill()
        customer=case.do("contact",kind="Customer",name="Pine Studio")["event"]
        before=ledger(case.c)
        with server(case.path,0) as http:
            thread=threading.Thread(target=http.serve_forever,daemon=True)
            thread.start()
            try:
                cfg=dict(url=f"http://127.0.0.1:{http.server_port}/",owner=owner,clerk=clerk,customer=customer,
                         vendor=example["contact"],blob=BYTES,shot=sys.argv[1] if len(sys.argv)>1 else "")
                subprocess.run(["node",str(here/"phase_a.cjs")],input=json.dumps(cfg),text=True,check=True,timeout=120)
            finally:
                http.shutdown()
                thread.join()
        case.reopen()
        book=case.c
        state=snapshot(book,DATES)
        assert book.info["locked"]==MARCH
        assert not state["unfinished"] and not book.events("Expense")
        assert [l for l in ledger(book) if l["kind"]!="Invoice"]==before
        assert [trial(book)[k] for k in ("5100","1000","2000")]==[10000,-10000,0]
        assert [trial(book,k)["1100"] for k in (MARCH,APRIL)]==[99900,100600]
        files=book.events("File",bill)
        assert len(files)==1 and download(book,dict(id=files[0]["id"]))["bytes"]==BYTES
        assert len(book.events("Closing review"))==1
        assert [e["actor"] for e in book.events("Invoice")]==[2,2]
        print("PASS reopened owner approval, two clerk invoices, receipt bytes, no extra expense or draft")
    finally:
        case.doCleanups()

if __name__=="__main__":run()
