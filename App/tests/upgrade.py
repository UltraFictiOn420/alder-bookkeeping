"""Smoke-test a copy of a legacy backup with distinct pristine portable ZIP files."""
from portable_test import http,launch,terminate_server
import secrets,tempfile,shutil,hashlib,sys
from pathlib import Path
from zipfile import ZipFile

def check(old,new):
    with tempfile.TemporaryDirectory(prefix="alder-version-check-") as folder:
        root=Path(folder)
        first=root/'v1'/'Alder Portable'
        last=root/'v2'/'Alder Portable'
        with ZipFile(old) as z: z.extractall(first.parent)
        if new.is_file():
            with ZipFile(new) as z: z.extractall(last.parent)
        else:
            shutil.copytree(new,last)
        who=dict(name="practice.owner",password=secrets.token_hex(15))
        when=dict(start="2020-01-01",end="2040-01-01")
        proc,url=launch(first)
        try:
            api,_=http(url)
            api("setup",**who)
            book=api("practice",scenario="Studio")["book"]
            api("answer",book=book,id=1,answer=2)
            state=api("state",book=book,**when)
            extra=None
            if "cheques" in state:
                extra=api("create",name="Legacy test",country="CA",currency="CAD",region="AB",
                          framework="ASPE",fiscal="1",structure="Corporation")["book"]
                base=dict(book=extra,code="TEMP-1",first="Test",last="Legacy",hire="2025-01-01",status="Active",
                          basis="Hourly",rate="20",cycle="Biweekly",category="Full-time",method="Cheque",region="AB")
                emp=api("employee",**base)["event"]
                rev=api("employee",**dict(base,id=emp,version=emp,rate="22",change="Undated legacy raise"))["event"]
                t=api("hours",book=extra,id=emp,day="2025-03-05",regular="8")["event"]
                api("timeDecision",book=extra,id=t,decision="Approved")
                oldpay=api("employee",**dict(base,code="TEMP-2",basis="Salary",rate="26000"))["event"]
                api("payRun",book=extra,staff=[dict(id=oldpay,version=oldpay)],start="2025-03-01",end="2025-03-14",
                    day="2025-03-16",bank="1000",ref="OLD",verified="yes")
                oldstate=api("state",book=extra,**when)
                api("issueCheques",book=extra,ids=[oldstate["cheques"]["ready"][0]["source"]],bank="1000",serial="612",verified="yes")
                oldstate=api("state",book=extra,**when)
            eid=api("upload",book=book,journal=state["lines"][0]["journal"],name="receipt.pdf",category="Receipt",bytes="JVBERi0xLjQgdGVzdA==")["event"]
        finally:
            terminate_server(proc)
        backup=next((first/"Backups").glob("*.sqlite3"))
        before=hashlib.sha256(backup.read_bytes()).digest()
        dest=last/"Books"/"Alder.sqlite3"
        assert not dest.exists()
        shutil.copyfile(backup,dest)
        proc,url=launch(last)
        try:
            api,_=http(url)
            api("login",**who)
            now=api("state",book=book,**when)
            for key in ("lines","balances","lessons"):
                assert state[key]==now[key],key
            assert now["staff"]==state.get("staff",[])
            assert now["timeRows"]==state.get("timeRows",[])
            if extra:
                after=api("state",book=extra,**when)
                for k in ("lines","balances","staff","timeRows"):
                    assert oldstate[k]==after[k],k
                assert after["cheques"]["register"][0]["serial"]==612 and after["cheques"]["register"][0]["amount"]==100000
                nextrev=api("employee",**dict(base,id=emp,version=rev,rate="25",change="April raise",effectiveFrom="2025-04-01"))["event"]
                api("payRun",book=extra,staff=[dict(id=emp,version=nextrev)],start="2025-03-01",end="2025-03-14",
                    day="2025-03-16",bank="1000",ref="NEW",verified="yes")
                latest=api("state",book=extra,**when)
                assert latest["cheques"]["ready"][0]["amount"]==17600
                assert latest["balances"]["1000"]==-117600
                print("PASS legacy employees, approved hours, original cheque, last undated rate, new dated raise")
            assert now["rates"]["editions"] and now["cheques"]["register"]==[]
            assert api("download",id=eid,book=book)["bytes"]=="JVBERi0xLjQgdGVzdA=="
            api("employee",book=book,code="NEW-1",first="Test",last="Worker",hire="2026-01-01",status="Active",basis="Hourly",
                rate="20",cycle="Biweekly",category="Full-time",method="Cheque",region="AB")
            assert api("workbook",report="all",book=book,**when)["bytes"]
        finally:
            terminate_server(proc)
        assert before==hashlib.sha256(backup.read_bytes()).digest()
        print("PASS legacy backup upgrade, balance, journal lines, attachments, training, new profile, isolated workbook and original backup preserved")

if __name__=="__main__":check(*[Path(x).resolve() for x in sys.argv[1:]])

