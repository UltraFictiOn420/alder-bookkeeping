"""Alder acceptance checks. All data lives in disposable test companies."""
import argparse, json, re, secrets, subprocess, sys, tempfile, threading
from pathlib import Path
sys.dont_write_bytecode=True
args=argparse.ArgumentParser(description=__doc__)
args.add_argument('app',type=Path,help="App directory inside a trusted extracted Alder build")
args.add_argument('--browser',action='store_true',help="Also use Node, Chrome, Playwright and pypdf")
options=args.parse_args()
app=options.app.resolve()
if not (app/'alder'/'staff.py').is_file() or not (app/'web'/'app.js').is_file():
    args.error("Use the App folder of an extracted Alder build.")
sys.path.insert(0,str(app))
from alder import VERSION
from tests.test_canada import CONFIG
from tests.test_kernel import Case
from tests.test_staff import PERSON, PERIOD, DATES
from tests.test_trade import Trade
from alder.workflow import snapshot
from alder.service import ledger
from alder.core import Problem
from alder.trade import open_item
from alder.banking import preview
from contextlib import contextmanager

@contextmanager
def temp(cls=Case):
    c=cls()
    c.setUp()
    try: yield c
    finally: c.doCleanups()


results=[]
def judge(name,ok,msg):
    results.append(dict(check=name,status="pass" if ok else "needs work",observed=msg))

def raise_case():
    with temp() as s:
        emp=s.do("employee",**PERSON)["event"]
        def time(day):
            hr=s.do("hours",id=emp,day=day,regular="8")["event"]
            s.do('timeDecision',id=hr,decision='Approved')
        time("2025-03-05")
        # Proposed field. Adapt to the candidate's actual API before accepting a fix.
        rev=s.do("employee",**dict(PERSON,id=emp,version=emp,rate="25",effectiveFrom="2025-04-01",change="Raise from April 1 only"))["event"]
        pay=[dict(id=emp,version=rev)]
        s.do('payRun',staff=pay,**dict(PERIOD,end='2025-03-14'))
        time("2025-04-05")
        s.do("payRun",staff=pay,**dict(PERIOD,start='2025-04-01',end='2025-04-14',day='2025-04-16',ref='P-2'))
        gross=[x["data"]["gross"] for x in sorted(s.c.events("Pay detail"),key=lambda x:x["day"])]
        judge("raise",gross==[16000,20000],"March and April gross in cents: "+str(gross))

def salary(auto):
    for short in (False,True):
        with temp() as s:
            emp=s.do("employee",**dict(PERSON,basis='Salary',rate='52000'))["event"]
            row=dict(id=emp,version=emp)
            if auto:
                row.update(calc='cra',setupVersion=s.do("taxSetup",id=emp,**CONFIG)['event'])
            args=dict(PERIOD,start='2026-07-06' if short else '2026-06-23',end='2026-07-06',day='2026-07-08')
            try:
                s.do('payRun',staff=[row],**args)
            except Problem as e:
                if not short or ledger(s.c) or s.c.events("Pay detail"): raise
                reason=str(e)
                ok=any(k in reason.lower() for k in ('period','partial','cycle','short','prorat','irregular'))
                msg=reason
            else:
                gross=s.c.events("Pay detail")[0]["data"]["gross"]
                if not short and gross!=200000: raise ValueError("Check the normal two-week salary.")
                ok=False
                msg="posted $%.2f gross"%(gross/100)
    judge('salary_auto' if auto else 'salary_manual',ok,"Normal 14 days $2,000. One day: "+msg)

def bank():
    with temp() as s:
        def src(row):
            return dict(bank='1000',csv='date,description,amount,reference\n'+row)
        first=src('2025-03-01,Paper,-12,REUSE')
        second=src('2025-03-02,Printer,-120,REUSE')
        if s.do('import',**first)['added']!=1 or s.do('import',**first)['added']!=0:
            raise ValueError("Check the initial import and exact repeat.")
        row=preview(s.c,second)[0]
        conflict=bool(row.get('conflict') or row.get('status')=='conflict')
        msg="Conflict shown" if conflict else "No conflict shown"
        if not conflict:
            msg+=", duplicate="+str(row.get('duplicate'))+", added="+str(s.do('import',**second)['added'])
        judge("bank",conflict,msg)

def lock():
    with temp(Trade) as s:
        s.issue()
        protected=False
        try: s.do("lock",day="2025-12-31",confirm="LOCK")
        except Problem: protected=True
        try: s.do('yearclose',day='2025-12-31',confirm='CLOSE')
        except Problem as e:
            judge('lock',False,'Year close blocked: '+str(e))
            return
        judge('lock',protected and len(s.c.events('Year close'))==1,"Guarded lock and normal close: "+str(protected))

def in_browser():
    from alder.http import server
    from alder.identity import password
    from pypdf import PdfReader
    with temp(Trade) as s, tempfile.TemporaryDirectory() as d:
        secret=secrets.token_hex(16)
        s.db.execute("UPDATE users SET password=? WHERE name='tester'",(password({"password":secret}),))
        i=s.issue(ref="INV-SAMPLE",evidence="INTERNALTEST714")
        for day,amount,ref in [("2025-03-20","40","part"),("2025-04-02","60","rest")]:
            s.do("settle",id=i,bank="1000",day=day,amount=amount,ref=ref)
        out=Path(d)/"invoice.pdf"
        with server(s.path,0) as http:
            thread=threading.Thread(target=http.serve_forever,daemon=True)
            thread.start()
            try:
                config=dict(url=f"http://127.0.0.1:{http.server_port}/",secret=secret,pdf=str(out))
                proc=subprocess.run(["node",str(Path(__file__).with_name('browser.cjs'))],text=True,capture_output=True,
                    input=json.dumps(config),encoding="utf8",timeout=65)
                if proc.returncode:
                    raise RuntimeError(proc.stderr[:900])
                checks=json.loads(proc.stdout)
            finally:
                http.shutdown()
                thread.join(4)
        paper=" ".join(" ".join(p.extract_text() or "" for p in PdfReader(out).pages).split())
        if "INV-SAMPLE" not in paper or "100.00" not in paper:
            raise ValueError("Invoice missing from PDF. Check the print template.")
        def due60(text):
            return bool(re.search(r"(?:outstanding|balance due|amount due)\D{0,25}60\.00\b",text,re.I))
        due=due60(checks["view"]) and due60(paper)
        judge("cutoff",due,"March list $60. Detail and PDF both show $60 due: "+str(due))
        exposed="INTERNALTEST714" in "".join(paper.split()) or re.search(r"\bJ\d{4,}\b",paper) is not None
        judge("privacy",not exposed,"Internal test label or journal ID in PDF: "+str(exposed))
        judge("draft",checks["retained"],"Escape preserved the two sample fields: "+str(checks["retained"]))

cases=[("raise",raise_case),("salary_manual",lambda:salary(False)),("salary_auto",lambda:salary(True)),("bank",bank),("lock",lock)]
if options.browser: cases.append(("browser",in_browser))
for name,fn in cases:
    try: fn()
    except Exception as e:
        results.append(dict(check=name,status="inconclusive",observed=str(e)))
print(json.dumps(dict(build=VERSION,browser=options.browser,results=results),indent=2))
sys.exit(2 if any(x["status"]=="inconclusive" for x in results) else int(any(x["status"]!="pass" for x in results)))

