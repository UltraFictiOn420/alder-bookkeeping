"""Run the practice workflow in local Chrome with a temporary server or a released Windows ZIP."""
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
import json,threading,subprocess,sys,secrets,zipfile
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from alder.core import init,db_open,Book
from alder.practice import SCENARIOS
from alder.http import server
from alder.service import trial
from run import verify


def run():
    with TemporaryDirectory() as folder:
        folder=Path(folder)
        companies=list(SCENARIOS)
        if "--quick" in sys.argv:companies=["Studio","Restaurant","Retail","Heating & plumbing"]
        opts=dict(companies=companies,all='--all' in sys.argv,secret=secrets.token_hex(18))
        if "--zip" in sys.argv:
            from tests.portable_test import launch,terminate_server
            with zipfile.ZipFile(sys.argv[sys.argv.index("--zip")+1]) as z:z.extractall(folder)
            root=folder/"Alder Portable"
            dbfile=root/"Books/Alder.sqlite3"
            proc,opts["url"]=launch(root)
        else:
            dbfile=folder/"test.sqlite3"
            init(dbfile)
            http=server(dbfile,0)
            t=threading.Thread(target=http.serve_forever,daemon=True)
            t.start()
            opts["url"]=f"http://127.0.0.1:{http.server_port}/"
        try:
            subprocess.run(["node",str(here/"practice.cjs")],input=json.dumps(opts),text=True,check=True,timeout=960)
        finally:
            if "--zip" in sys.argv:terminate_server(proc)
            else:
                http.shutdown()
                t.join()
                http.server_close()
        init(dbfile)
        with closing(db_open(dbfile)) as db:
            verify(db)
            rows=db.execute("select id from books where practice=1 order by id").fetchall()
            assert len(rows)==len(companies)
            for i,r in enumerate(rows):
                c=Book(db,1,r[0])
                assert len(c.events("Payroll"))==(14 if not i or opts['all'] else 13)
                assert len(c.events("Pay detail"))==(62 if not i or opts['all'] else 57)
                assert sum(trial(c).values())==0
                if i==0 or opts['all']:
                    for ref in ("JD-OPEN2","JD-DUE2"):
                        assert len(c.events("Payment",next(x["id"] for x in c.events() if (x["ref"] or "").endswith(ref[2:]))))==1
        print("PASS reopened",len(rows),"companies, all posted payroll runs and statements, balanced ledgers, customer and vendor payments.")


if __name__=="__main__":run()

