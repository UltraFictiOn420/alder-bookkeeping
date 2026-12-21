"""Check the real 0.3.3 -> 0.5.0 boundary. Supply two trusted, pristine Windows ZIPs."""
import hashlib, secrets, shutil, sqlite3, subprocess, sys, tempfile
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile
from portable_test import launch,terminate_server,http,python_exe,child_env


def check(older,current):
    def fingerprint(path):
        return hashlib.sha256(path.read_bytes()).digest()

    with tempfile.TemporaryDirectory() as folder:
        def extract(name,archive):
            root=Path(folder)/name
            with ZipFile(archive) as z:
                assert z.testzip() is None
                z.extractall(root)
            return root/"Alder Portable"
        old=extract("earlier",older)
        new=extract("current",current)
        who=dict(name="alder.test",password=secrets.token_hex(16))
        dates=dict(start="2025-01-01",end="2025-12-31")
        proc,url=launch(old)
        try:
            api,_=http(url)
            api("setup",**who)
            book=api("create",name="Upgrade check",country="CA",region="AB",currency="CAD",
                     framework="ASPE",fiscal="1",structure="Corporation")["book"]
            s=api("contact",book=book,kind="Supplier",name="Prairie Paper")["event"]
            payload=dict(book=book,day="2025-03-01",due="2025-04-01",kind="Bill",ref="001",contact=s,
                         amount="100",code="5100",memo="Paper",tax="Outside scope",evidence="Test")
            bill=api("issue",**payload)["event"]
            api("saveWork",book=book,kind="Journal",fields={"memo":"Opening draft"},items=[])
            api("upload",book=book,journal=1,name="paper.pdf",category="Invoice",bytes="JVBERi0xLjQgdGVzdA==")
            before=api("state",book=book,**dates)
        finally:terminate_server(proc)
        source=next((old/"Backups").glob("*.sqlite3"))
        original=fingerprint(source)
        db=new/"Books/Alder.sqlite3"
        shutil.copyfile(source,db)
        proc,url=launch(new)
        try:
            api,_=http(url)
            api("login",**who)
            active=api("state",book=book,**dates)
            assert active["balances"]=={**before["balances"],"1160":0}
            for k in ("origin","lines","unfinished","documents","matches","events"):
                assert before[k]==active[k],k
            assert not active["duplicateBills"]
        finally:terminate_server(proc)
        assert fingerprint(source)==original
        checkpoint,=list((new/"Books").glob("Before-Alder-050-*.sqlite3"))
        with closing(sqlite3.connect(checkpoint)) as c:
            assert c.execute("PRAGMA user_version").fetchone()[0]==2
            assert c.execute("select count(*) from files").fetchone()[0]==1
        with closing(sqlite3.connect(db)) as c:
            assert c.execute("PRAGMA user_version").fetchone()[0]==4
        print("PASS format 2 checkpoint and upgrade to format 4. Company history, draft and attachment preserved.")
        older_copy=extract("unsupported writer",older)
        child=older_copy/"Books/Alder.sqlite3"
        shutil.copyfile(db,child)
        prior=fingerprint(child)
        proc=subprocess.run([str(python_exe(older_copy)),"-B","-I","-S","-X","utf8",str(older_copy/"App/portable.py")],
                input="STOP\n",text=True,capture_output=True,timeout=25,env=child_env(),creationflags=subprocess.CREATE_NO_WINDOW)
        assert proc.returncode and "READY " not in proc.stdout and "Unknown database version" in proc.stdout+proc.stderr
        assert fingerprint(child)==prior
        print("PASS 0.3.3 refused the upgraded file and left every byte intact.")
        fresh=extract("reopen refused copy",current)
        shutil.copyfile(child,fresh/"Books/Alder.sqlite3")
        proc,url=launch(fresh)
        try:
            api,_=http(url)
            api("login",**who)
            after=api("state",book=book,**dates)
            bills=[e for e in after["events"] if e["kind"]=="Bill"]
            assert len(bills)==1 and bills[0]["id"]==bill and bills[0]["ref"]=="001"
            assert after["balances"]["2000"]==-10000 and after["balances"]["5100"]==10000
            assert after["lines"]==before["lines"] and after["unfinished"]==before["unfinished"]
            file=next(e for e in after["events"] if e["kind"]=="File")
            assert api("download",book=book,id=file["id"])["bytes"]=="JVBERi0xLjQgdGVzdA=="
        finally:terminate_server(proc)
        assert not list((fresh/"Books").glob("Before-*"))
        print("PASS returned copy reopened in 0.5.0 with one $100 bill 001, original evidence, correct liability and no second migration.")


if __name__=="__main__":
    check(*[Path(x).resolve() for x in sys.argv[1:]])

