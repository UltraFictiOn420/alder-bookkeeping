"""Run the transfer workflow in local Chrome with a temporary server or a released Windows ZIP."""
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
import os,json,threading,subprocess,sys,secrets,zipfile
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
        opts=dict(folder=str(folder),secret=secrets.token_hex(18))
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
            subprocess.run(["node",str(here/"transfer.cjs")],input=json.dumps(opts),text=True,check=True,timeout=450)
        finally:
            if "--zip" in sys.argv:terminate_server(proc)
            else:
                http.shutdown()
                t.join()
                http.server_close()
        init(dbfile)
        with closing(db_open(dbfile)) as db:
            verify(db)

            result=db.execute("SELECT book,undone FROM transfers ORDER BY book").fetchall()
            assert len(result)==2 and result[0][1] and not result[1][1]
            b=Book(db,1,result[1][0])
            assert sum(trial(b).values())==0 and len(b.events("Invoice"))==2
            assert db.execute("SELECT count(*) FROM journals WHERE memo='First click'").fetchone()[0]==1
            assert len(list(dbfile.parent.glob("Before-Sage-*.sqlite3")))==2
            print("PASS archive, two checkpoints, posted transfer and corrected entry after restart")
        from pypdf import PdfReader
        for kind in ["General ledger","Trial balance","Employee earnings","Tax working paper","Leave activity"]:
            pdf=PdfReader(folder/(kind+".pdf"))
            if kind=="General ledger":assert len(pdf.pages)>5
            for i,page in enumerate(pdf.pages,1):
                body=" ".join(page.extract_text().split())
                assert all(x in body for x in ["Juniper Design Co.",kind,"CAD","2026-",f"{i} / {len(pdf.pages)}"]),body[:320]+body[-130:]
                if kind=="General ledger":assert "Description" in body and "Balance" in body
            print("PASS",kind,len(pdf.pages),"identified pages")


if __name__=="__main__":run()
