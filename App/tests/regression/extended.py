"""Browser, PDF and persistence tests. Uses disposable training companies only."""
import json, secrets, subprocess, sys, tempfile, threading
from pathlib import Path
from pypdf import PdfReader
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from tests.test_trade import Trade
from tests.test_staff import PERSON, PERIOD
from alder.http import server
from alder.identity import password
from alder.core import db_open
from alder.service import ledger

def run(case,folder):
    secret=secrets.token_hex(16)
    case.db.execute("UPDATE users SET password=? WHERE name='tester'",(password({"password":secret}),))
    items=[dict(item=f"Sample line {i:02d}",code="4100",qty="1",price="10",discount="0") for i in range(1,61)]
    case.issue(ref="INV-LONG",items=items,evidence="HIDDEN714")
    case.issue(ref="INV-TWO")
    case.issue(ref="INV-THREE")
    case.issue("Bill",ref="B-100")
    case.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-01,Paper,-12,REUSE")
    person=case.do("employee",**PERSON)["event"]
    salary=case.do("employee",**dict(PERSON,code="E-200",first="Lou",basis="Salary",rate="52000"))["event"]
    for date in ["2025-03-02","2025-03-10"]:
        t=case.do("hours",day=date,id=person,regular="4")["event"]
        case.do("timeDecision",id=t,decision="Approved")
    initial=len(ledger(case.c))
    pdf=folder/"long.pdf"
    for stage in (1,2):
        with server(case.path,0) as http:
            thread=threading.Thread(target=http.serve_forever,daemon=True)
            thread.start()
            try:
                config=dict(stage=stage,url=f"http://127.0.0.1:{http.server_port}/",secret=secret,pdf=str(pdf),emp=person,salary=salary)
                subprocess.run(["node",str(here/"extended.cjs")],text=True,input=json.dumps(config),check=True,timeout=105)
            finally:
                http.shutdown()
                thread.join(4)
        if stage==1:
            assert len(ledger(case.c))==initial
            case.db.close()
            case.db=db_open(case.path)
            case.addCleanup(case.db.close)
        else:
            assert sum(1 for x in case.c.events("Invoice") if x["ref"]=="RESUMED")==1
            assert not case.db.execute("SELECT 1 FROM unfinished").fetchall()
            assert len(case.c.events("Bank row"))==2
    text=[" ".join((p.extract_text() or "").split()) for p in PdfReader(pdf).pages]
    print("PDF pages",len(text),"characters",[len(x) for x in text])
    assert len(text)>=2
    for i,t in enumerate(text):
        assert "INV-LONG" in t and "HIDDEN714" not in t,(i,t[:130])
    merged=" ".join(text)
    for n in range(1,61):
        assert merged.count(f"Sample line {n:02d}")==1,n
    assert "Outstanding" in text[-1] and "600.00" in text[-1],text[-1][-140:]
    print("PASS every PDF page identified, 60 lines once each, final total, no internal evidence")

if __name__=="__main__":
    case=Trade()
    try:
        case.setUp()
        with tempfile.TemporaryDirectory() as tmp: run(case,Path(tmp))
    finally: case.doCleanups()

