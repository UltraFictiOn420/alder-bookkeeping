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


def exercise(legacy):
    c=Controls()
    c.setUp()
    try:
        secret=secrets.token_hex(16)
        c.db.execute("UPDATE users SET password=? WHERE name='tester'",(password({"password":secret}),))
        emp=c.emp()
        t=c.time(emp,"2025-03-27")
        line=c.cash()
        row=c.bankrow()
        customer=c.do("contact",kind="Customer",name="Buyer")["event"]
        doc=c.do("issue",kind="Invoice",contact=customer,ref="HISTORY",day="2025-03-01",
            due="2025-03-15",amount="100",code="4100",memo="Sale",tax="Outside scope",evidence="Fixture")["event"]
        for amount,day,ref in [("40","2025-03-20","PARTIAL"),("60","2025-04-02","LATER")]:
            c.do("settle",day=day,id=doc,amount=amount,bank="1000",ref=ref)
        for name in ("Paper House","Tool Shed"):
            supplier=c.do("contact",kind="Supplier",name=name)["event"]
            c.do("issue",kind="Bill",contact=supplier,ref="001",day="2025-03-05",due="2025-03-20",
                 amount="30",code="5100",memo="Supplies",tax="Outside scope",evidence="Fixture")
        c.do("leave",day="2025-04-01",bank="vacation",hours="8",id=emp,note="Award")
        pdf=c.path.parent/"march.pdf"
        if legacy:
            c.legacy_lock()
        before=ledger(c.c)
        with server(c.path,0) as http:
            thread=threading.Thread(target=http.serve_forever,daemon=True)
            thread.start()
            try:
                cfg=dict(legacy=legacy,pdf=str(pdf),emp=emp,supplier=supplier,url=f"http://127.0.0.1:{http.server_port}/",secret=secret,line=line,row=row)
                subprocess.run(["node",str(here/"controls.cjs")],input=json.dumps(cfg),text=True,check=True,timeout=100)
            finally:
                http.shutdown()
                thread.join()
        text=" ".join(" ".join(page.extract_text().split()) for page in PdfReader(pdf).pages)
        assert "Outstanding" in text and "60.00" in text.split("Outstanding")[-1] and "LATER" not in text, text
        assert len(c.c.events("Bill"))==2
        if not legacy:
            assert len(c.c.events("Leave change"))==3
        assert c.c.info["locked"]==MARCH and ledger(c.c)==before
        assert len(c.c.events("Reconciliation"))==1
        assert [(x["id"],x["status"]) for x in snapshot(c.c,dict(start="2025-03-01",end=MARCH))["timeRows"]]==[(t,"Approved")]
        print("PASS", "locked company recovery" if legacy else "later receipts, cutoff, time review, statement and final lock")
    finally:
        c.doCleanups()


if __name__=="__main__":
    for legacy in (False,True):
        exercise(legacy)

