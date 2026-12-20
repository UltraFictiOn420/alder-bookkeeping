from pathlib import Path
import sys,json,subprocess,tempfile
root=Path(__file__).resolve().parent
app=root.parent/"App"
sys.path.insert(0,str(app))
from tests.test_kernel import Case,BASE
from alder.workflow import snapshot
from alder.operations import DEDUCTIONS,EMPLOYER
c=Case()
try:
    c.setUp()
    s=snapshot(c.c,dict(start="2026-01-01",end="2026-12-31"))
    info=dict(employee=DEDUCTIONS,employer=EMPLOYER,reports={name:dict(note=r["note"],columns=r["columns"]) for name,r in s["reports"].items()})
finally:
    c.doCleanups()
subprocess.run(["node",str(root/"manual.mjs")],input=json.dumps(info),cwd=root,check=True,text=True,encoding="utf8")
