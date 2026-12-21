"""Synthetic capacity exercise. Never takes an existing ledger path."""
from pathlib import Path
import sys,json,threading,secrets,subprocess,time
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from tests.test_kernel import Case
from alder.core import transaction,pack
from alder.identity import password
from alder.service import list_books
from alder.windows import window
from alder.http import server
from run import verify


def check(case):
    db=case.db
    c=case.c
    secret=secrets.token_hex(18)
    db.execute("UPDATE users SET password=? WHERE name='tester'",(password(dict(password=secret)),))
    start=time.monotonic()
    with transaction(db):
        for i in range(100000):
            when=f"2025-{1+i%12:02d}-01"
            jid=db.execute("""INSERT INTO journals(book,day,memo,kind,actor,stamp)
                VALUES(?,?,?,'Journal',1,?)""",(case.book,when,"Sale "+str(i),when)).lastrowid
            db.executemany("INSERT INTO lines(book,journal,code,amount) VALUES(?,?,?,?)",
                [(case.book,jid,"1000",25),(case.book,jid,"4100",-25)])
            db.execute("UPDATE journals SET sealed=1 WHERE id=?",(jid,))
            c.audit("Post Journal",f"J{jid} · {when}")
    print("Seed seconds",round(time.monotonic()-start,2))
    verify(db)
    assert list_books(db,1)[0]["large"]
    p=dict(mode="ledger",start="2025-01-01",end="2025-12-31")
    a=window(case.c,p)
    assert a["bank"]==a["income"]==2500000
    p["start"]="2025-12-01"
    for key in ("ledger","audit"):
        start=time.monotonic()
        result=window(case.c,dict(p,mode=key))
        elapsed=time.monotonic()-start
        assert len(result["rows"])==100 and result["more"]
        assert result["income"]==8333*25 and result["bank"]==2500000
        size=len(pack(result).encode())
        assert size<50000
        print("PASS",key,"first page bytes",size,"seconds",round(elapsed,3))
    with server(case.path,0) as http:
        thread=threading.Thread(target=http.serve_forever,daemon=True)
        thread.start()
        try:
            subprocess.run(["node",str(here/"capacity.cjs")],input=json.dumps(dict(url=f"http://127.0.0.1:{http.server_port}/",secret=secret)),text=True,check=True,timeout=90)
        finally:
            http.shutdown()
            thread.join()


if __name__=="__main__":
    c=Case()
    c.setUp()
    try:check(c)
    finally:c.doCleanups()
