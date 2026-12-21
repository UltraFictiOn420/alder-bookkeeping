"""Upgrade a verified 0.3.2 fixture, repair it, and check older writers on disposable branches."""
from portable_test import http, launch, terminate_server, child_env, python_exe
from pathlib import Path
from zipfile import ZipFile
import hashlib, secrets, shutil, sqlite3, subprocess, sys, tempfile
from contextlib import closing

def test(earlier,base,current):
    with tempfile.TemporaryDirectory() as scratch:
        def extract(name,z):
            target=Path(scratch)/name/"Alder Portable"
            if z.is_file():
                with ZipFile(z) as f: f.extractall(target.parent)
            else: shutil.copytree(z,target)
            return target
        old=extract("base",base)
        new=extract("current",current)
        who=dict(name="owner.practice",password=secrets.token_hex(16))
        dates=dict(start="2025-01-01",end="2025-12-31")
        proc,url=launch(old)
        try:
            api,_=http(url)
            api("setup",**who)
            book=api("create",name="Equipment upgrade",country="CA",region="AB",currency="CAD",
                framework="ASPE",structure="Corporation",fiscal="1")["book"]
            employee=api("employee",book=book,code="AR1",first="Jane",last="Test",hire="2025-01-01",status="Active",
                basis="Hourly",category="Full-time",method="Direct deposit",rate="20",region="AB",cycle="Biweekly")["event"]
            hour=api("hours",book=book,id=employee,day="2025-03-27",vacation="8")["event"]
            api("timeDecision",book=book,id=hour,decision="Approved")
            machine=api("asset",book=book,bank="1000",ref="LATHE",name="Lathe",amount="1200",months="12",day="2025-02-20")["event"]
            api("depreciate",book=book,id=machine,day="2025-02-28",ref="02",name="Lathe charge")
            vendor=api("contact",book=book,kind="Supplier",name="Ink")["event"]
            bill=dict(book=book,day="2025-04-01",due="2025-04-10",kind="Bill",ref="001",contact=vendor,amount="100",
                 code="5100",memo="Supplies",tax="Outside scope",evidence="Test")
            api("issue",**bill)
            api("lock",book=book,day="2025-03-31",confirm="LOCK")
            api("saveWork",book=book,kind="Bill",fields={"memo":"Draft test"},items=[])
            api("upload",book=book,journal=1,name="sample.pdf",category="Receipt",bytes="JVBERi0xLjQgdGVzdA==")
            prior=api("state",book=book,**dates)
        finally: terminate_server(proc)
        src=next((old/"Backups").glob("*.sqlite3"))
        before=hashlib.sha256(src.read_bytes()).digest()
        def copy(path,folder):
            dest=folder/"Books"/"Alder.sqlite3"
            assert not dest.exists()
            shutil.copyfile(path,dest)
            return dest
        db=copy(src,new)
        proc,url=launch(new)
        try:
            api,_=http(url)
            api("login",**who)
            now=api("state",book=book,**dates)
            assert now["balances"]=={**prior["balances"],"1160":0}
            for k in ("lines","timeRows","unfinished","staff","documents"):
                assert now[k]==prior[k],k
            assert now["charges"][0]["locked"]
            api("scheduleCharges",book=book,id=machine,index=2,day="2025-04-30",through="2025-04-30",
                confirmed="yes",reason="Checked the original asset schedule")
            api("correctTime",book=book,id=hour,regular="6",day="2025-04-01",reason="Verified shift was six regular hours",confirmed="yes")
            api("payRun",book=book,staff=[dict(id=employee,version=employee)],start="2025-03-24",end="2025-04-06",
                day="2025-04-07",bank="1000",ref="FIX",verified="yes")
            corrected=api("state",book=book,**dates)
            assert corrected["balances"]["5500"]==12000 and corrected["balances"]["1590"]==-30000
            assert corrected["book"]["locked"]=="2025-03-31"
            assert [x for x in corrected["lines"] if x["day"]<="2025-03-31"]==[x for x in prior["lines"] if x["day"]<="2025-03-31"]
            api("depreciate",book=book,id=machine,day="2025-05-31",name="May",ref="05")
            assert api("state",book=book,**dates)["balances"]["1590"]==-40000
        finally: terminate_server(proc)
        assert before==hashlib.sha256(src.read_bytes()).digest()
        with closing(sqlite3.connect(next((new/"Books").glob("Before-*.sqlite3")))) as conn:
            assert conn.execute("pragma user_version").fetchone()[0]==1
            assert conn.execute("select count(*) from files").fetchone()[0]==1
        print("PASS 0.3.2 backup, migration checkpoint, exact history, April catch-up, May continuation and corrected payroll")
        for n,v in enumerate([earlier,base]):
            target=extract("refuse"+str(n),v)
            child=copy(db,target)
            fingerprint=hashlib.sha256(child.read_bytes()).digest()
            r=subprocess.run([str(python_exe(target)),"-B","-I","-S","-X","utf8",str(target/"App"/"portable.py")],
                input="STOP\n",text=True,capture_output=True,timeout=20,env=child_env(),creationflags=subprocess.CREATE_NO_WINDOW)
            assert not r.stdout.startswith("READY") and "Unsupported schema" in r.stdout+r.stderr,(r.stdout,r.stderr)
            assert fingerprint==hashlib.sha256(child.read_bytes()).digest()
            print("PASS older portable writer refused format 4 without changing the file",v.name)
        wrong=extract("return",earlier)
        copy(src,wrong)
        proc,url=launch(wrong)
        try:
            api,_=http(url)
            api("login",**who)
            api("issue",**bill)
        finally: terminate_server(proc)
        newer=extract("detect",current)
        copy(next((wrong/"Backups").glob("*.sqlite3")),newer)
        proc,url=launch(newer)
        try:
            api,_=http(url)
            api("login",**who)
            result=api("state",book=book,**dates)
            assert result["duplicateBills"][0]["ref"]=="001" and result["balances"]["2000"]==-20000
            assert api("closeReview",book=book,day="2025-04-30")["duplicates"]
        finally: terminate_server(proc)
        print("PASS both references identified in a returned legacy copy without rewriting either liability")

if __name__=="__main__":
    test(*[Path(x).resolve() for x in sys.argv[1:]])

