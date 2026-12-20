"""Smoke-test a copy of a legacy backup with distinct pristine portable ZIP files."""
from portable_test import http,launch,terminate_server
import secrets,tempfile,shutil,hashlib,sys
from pathlib import Path
from zipfile import ZipFile

def compare_staff(old,new):
    # Compare every original field, including balances. Only the dated projections are new.
    extra={b+k for b in ("vacation","sick") for k in ("Minimum","Ledger")}
    assert old==[{k:v for k,v in p.items() if k not in extra} for p in new]
    for p in new:
        for b in ("vacation","sick"):
            assert p[b+"Balance"]==p[b+"Ledger"]["available"]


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
            extra=legacy=None
            if "cheques" in state:
                extra=api("create",name="Legacy test",country="CA",currency="CAD",region="AB",
                          framework="ASPE",fiscal="1",structure="Corporation")["book"]
                base=dict(book=extra,code="TEMP-1",first="Test",last="Legacy",hire="2025-01-01",status="Active",
                          basis="Hourly",rate="20",cycle="Biweekly",category="Full-time",method="Cheque",region="AB")
                emp=api("employee",**base)["event"]
                dated="unfinished" in state
                rev=api("employee",**dict(base,id=emp,version=emp,rate="22",change="Legacy raise",
                    **({"effectiveFrom":"2025-02-01"} if dated else {})))["event"]
                t=api("hours",book=extra,id=emp,day="2025-03-05",regular="8")["event"]
                api("timeDecision",book=extra,id=t,decision="Approved")
                oldpay=api("employee",**dict(base,code="TEMP-2",basis="Salary",rate="26000"))["event"]
                api("payRun",book=extra,staff=[dict(id=oldpay,version=oldpay)],start="2025-03-01",end="2025-03-14",
                    day="2025-03-16",bank="1000",ref="OLD",verified="yes")
                oldstate=api("state",book=extra,**when)
                api("issueCheques",book=extra,ids=[oldstate["cheques"]["ready"][0]["source"]],bank="1000",serial="612",verified="yes")
                oldstate=api("state",book=extra,**when)
                legacy=api("create",name="Locked company",country="CA",currency="CAD",region="AB",
                           framework="ASPE",fiscal="1",structure="Corporation")["book"]
                worker=api("employee",**dict(base,book=legacy))["event"]
                pending=api("hours",book=legacy,id=worker,day="2025-03-05",regular="8")["event"]
                api("journal",book=legacy,kind="Journal",day="2025-03-10",memo="Sale",
                    lines=[dict(code="1000",debit="100"),dict(code="4100",credit="100")])
                api("import",book=legacy,bank="1000",csv="date,description,amount,reference\n2025-03-15,Sale,100,L1")
                vendor=api("contact",book=legacy,kind="Supplier",name="Original vendor")["event"]
                bill=dict(book=legacy,contact=vendor,kind="Bill",day="2025-03-01",due="2025-03-31",ref="001",
                          amount="10",memo="Supplies",code="5100",tax="Outside scope",evidence="Fixture")
                api("issue",**bill)
                if dated:
                    api("saveWork",book=legacy,kind="Bill",fields={"ref":"Unfinished bill"},items=[])
                api("lock",book=legacy,day="2025-03-31",confirm="LOCK")
                prior=api("state",book=legacy,**when)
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
            compare_staff(state.get("staff",[]),now["staff"])
            assert now["timeRows"]==state.get("timeRows",[])
            if extra:
                after=api("state",book=extra,**when)
                compare_staff(oldstate["staff"],after["staff"])
                for k in ("lines","balances","timeRows"):
                    assert oldstate[k]==after[k],k
                assert after["cheques"]["register"][0]["serial"]==612 and after["cheques"]["register"][0]["amount"]==100000
                nextrev=api("employee",**dict(base,id=emp,version=rev,rate="25",change="April raise",effectiveFrom="2025-04-01"))["event"]
                api("payRun",book=extra,staff=[dict(id=emp,version=nextrev)],start="2025-03-01",end="2025-03-14",
                    day="2025-03-16",bank="1000",ref="NEW",verified="yes")
                latest=api("state",book=extra,**when)
                assert latest["cheques"]["ready"][0]["amount"]==17600
                assert latest["balances"]["1000"]==-117600
                print("PASS older employee files, approved hours, cheque, historical rate and new dated raise")
                before_fix=api("state",book=legacy,**when)
                for k in ("lines","balances","timeRows","documents"):
                    assert before_fix[k]==prior[k],k
                assert before_fix["unfinished"]==prior.get("unfinished",[])
                assert before_fix["bankOpen"][0]["held"]
                assert api("closeReview",book=legacy,day="2025-03-31")["timeCount"]==1
                line=next(x["id"] for x in before_fix["lines"] if x["code"]=="1000")
                api("recoverTime",book=legacy,id=pending,confirmed="yes",decision="Approved",note="Reviewed time sheet")
                api("recoverBank",book=legacy,day="2025-03-31",bank="1000",ending="100",reason="Signed statement",
                    confirmed="yes",pairs=[dict(line=line,row=before_fix["bankOpen"][0]["id"])])
                fixed=api("state",book=legacy,**when)
                assert fixed["lines"]==prior["lines"] and fixed["book"]["locked"]=="2025-03-31"
                assert fixed["timeRows"][0]["status"]=="Approved" and len(fixed["matches"])==1
                assert fixed["unfinished"]==prior.get("unfinished",[])
                api("payRun",book=legacy,staff=[dict(id=worker,version=worker)],start="2025-03-01",end="2025-03-14",
                    day="2025-04-02",bank="1000",ref="REPAIRED",verified="yes")
                other=api("contact",book=legacy,kind="Supplier",name="Another vendor")["event"]
                api("issue",**dict(bill,contact=other,day="2025-04-01",due="2025-04-30"))
                final=api("state",book=legacy,**when)
                assert final["balances"]["1000"]==-6000
                assert [x["ref"] for x in final["documents"]].count("001")==2
                print("PASS trapped time, locked bank match, prior draft, two suppliers and next open payroll")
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

