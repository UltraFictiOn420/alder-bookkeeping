"""Preserve 0.4.0 homework and client records while starting a completely separate practice copy."""
import secrets,shutil,sys,tempfile,hashlib
from pathlib import Path
from zipfile import ZipFile
from portable_test import launch,terminate_server,http


def check(older,current):
    with tempfile.TemporaryDirectory() as folder:
        def extract(name,archive):
            path=Path(folder)/name
            with ZipFile(archive) as z:
                assert not z.testzip()
                z.extractall(path)
            return path/"Alder Portable"
        old=extract("previous",older)
        new=extract("next",current)
        who=dict(name="practice.owner",password=secrets.token_hex(18))
        dates=dict(start="2020-01-01",end="2040-01-01")
        original={}
        proc,url=launch(old)
        try:
            api,_=http(url)
            api("setup",**who)
            client=api("create",name="Separate ledger",country="CA",region="AB",currency="CAD",framework="ASPE",fiscal="1",structure="Corporation")["book"]
            api("journal",book=client,kind="Opening",day="2026-01-01",memo="Opening",lines=[
                dict(code="1000",debit="723.80"),dict(code="3000",credit="723.80")])
            for k in ["Studio","Heating & plumbing"]:
                b=api("practice",scenario=k)["book"]
                api("answer",book=b,id=1,answer=2)
                api("saveWork",book=b,kind="Journal",fields={"memo":"My unfinished work"},items=[])
                original[b]=api("state",book=b,**dates)
        finally:terminate_server(proc)
        original_file=old/"Books/Alder.sqlite3"
        prior=hashlib.sha256(original_file.read_bytes()).digest()
        shutil.copyfile(original_file,new/"Books/Alder.sqlite3")
        proc,url=launch(new)
        active=[]
        try:
            api,_=http(url)
            api('login',**who)
            for old_id,s in original.items():
                item=api("state",book=old_id,**dates)
                assert not item["payday"] and item["lessons"][0]["passed"] and item["unfinished"]==s["unfinished"]
                fresh=api("practice",scenario=item["book"]["config"]["classification"])["book"]
                assert fresh not in original
                active.append(fresh)
                state=api("state",book=fresh,**dates)
                assert len(state["staff"])==5 and not state["lessons"][0]["passed"]
                p=state["payday"]
                assert len(p["details"])==5
                api("payRun",book=fresh,verified="yes",**{k:p[k] for k in ("staff","day","start","end","bank","ref")})
        finally:terminate_server(proc)
        proc,url=launch(new)
        try:
            api,_=http(url)
            api("login",**who)
            for original_id,s in original.items():
                again=api("state",book=original_id,**dates)
                assert all(again[k]==s[k] for k in ["events","lines","unfinished","lessons"])
                assert all(again["balances"].get(k)==v for k,v in s["balances"].items())
                assert {k:v for k,v in again["balances"].items() if k not in s["balances"]}=={"1160":0}
            for b in active:
                state=api("state",book=b,**dates)
                assert state["payday"]["paid"]==5 and len([e for e in state["events"] if e["kind"]=="Pay detail"])==57
            client_data=api("state",book=client,**dates)
            assert not client_data["payday"] and client_data["stats"]["cash"]==72380 and not client_data["staff"] and not client_data["unfinished"]
        finally:terminate_server(proc)
        assert prior==hashlib.sha256(original_file.read_bytes()).digest()
        print("PASS 0.4.0 practice upgrade, preserved two original books, draft work, lessons and isolated client. Both new payroll batches survived restart.")


if __name__=="__main__":check(*[Path(x).resolve() for x in sys.argv[1:]])

