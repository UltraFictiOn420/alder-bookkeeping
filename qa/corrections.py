"""Drive corrections and a split payroll through the user interface with portable fixtures."""
import sys, secrets, subprocess, threading, json
from pathlib import Path
from datetime import date
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/"App"))
from tests.test_review_041 import Review
from alder.core import Book,transaction
from alder.identity import password
from alder.service import ledger,trial
from alder.http import server
from alder.practice_pay import current
from alder.corrections import matches
from run import verify


def check(case):
    secret=secrets.token_hex(18)
    case.db.execute("UPDATE users SET password=? WHERE name='tester'",(password(dict(password=secret)),))
    a,b=case.doc(ref="First"),case.doc(ref="Second")
    bill=case.doc("Bill","Supplier")
    for i in (1,2):
        case.do("journal",kind="Journal",day="2025-03-01",memo=f"Payment {i}",lines=[
            dict(code="1000",debit="40"),dict(code="4100",credit="40")])
    case.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-01,Payment 1,40,A\n2025-03-01,Payment 2,40,B")
    r=[x["id"] for x in case.c.events("Bank row")]
    l=[x["id"] for x in ledger(case.c) if x["code"]=="1000"]
    case.do("reconcile",bank="1000",pairs=[dict(row=x,line=y) for x,y in zip(r,l[::-1])],ending="80",day="2025-03-31")
    case.do("settle",id=a,bank="1000",amount="40",ref="Receipt",day="2025-04-02")
    case.do("settle",id=bill,bank="1000",amount="100",ref="Payment",day="2025-04-02")
    c=case.sample("Studio")
    roster=current(c,c.events())
    jamie=next(x for x in c.events("Employee") if x["ref"]=="JD-103")
    case.do("payRun",book=c.id,start="2026-12-01",end="2026-12-01",day="2026-12-15",ref="SHORT",
        bank="1000",verified="yes",staff=[dict(id=jamie["id"],version=next(x["version"] for x in roster["staff"] if x["id"]==jamie["id"]))])
    with server(case.path,0) as http:
        t=threading.Thread(target=http.serve_forever,daemon=True)
        t.start()
        try:
            cfg=dict(url=f"http://127.0.0.1:{http.server_port}/",secret=secret,a=a,b=b,bill=bill,studio=c.id)
            subprocess.run(["node",str(here/"corrections.cjs")],input=json.dumps(cfg),text=True,check=True,timeout=165)
        finally:
            http.shutdown()
            t.join()
    assert {x["bankrow"]:x["line"] for x in matches(case.c)}==dict(zip(r,l))
    bal=trial(case.c)
    assert bal["1000"]==4500 and bal["1160"]==0 and bal["1100"]==13500,bal
    assert not current(c,c.events())["staff"]
    verify(case.db)
    print("PASS linked corrections, cash, supplier credit closure, 82 hours covered and all journals verified")


if __name__=="__main__":
    case=Review()
    case.setUp()
    try:check(case)
    finally:case.doCleanups()
