"""Alder Books • use python run.py --help for local operating commands."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import sqlite3
import threading
import time
import webbrowser
from alder import VERSION
from alder.core import db_open, init, require, Problem, digest


def verify(db, legacy=False):
    require(db.execute("PRAGMA user_version").fetchone()[0] in ((1,2,3,4) if legacy else (4,)),"Unsupported schema. Use the matching release.")
    if db.execute("PRAGMA user_version").fetchone()[0]==4:
        require(db.execute("SELECT minimum FROM reader_floor WHERE id=1").fetchone()[0]=="0.5.0","Use the indicated minimum Alder reader.")
    require(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok","SQLite integrity failed.")
    require(not db.execute("PRAGMA foreign_key_check").fetchall(),"A relationship is broken.")
    require(not db.execute("""SELECT j.id FROM journals j LEFT JOIN lines l ON l.journal=j.id GROUP BY j.id
                             HAVING j.sealed<>1 OR count(DISTINCT l.code)<2 OR sum(l.amount)<>0""").fetchall(),
            "A journal failed verification.")
    for stored,blob in db.execute("SELECT json_extract(e.data,'$.sha256'),f.content FROM events e JOIN files f ON f.event=e.id"):
        require(digest(blob)==stored,"Evidence digest mismatch.")


def copy_checked(source,target,legacy=False):
    require(source.is_file(),"Choose an existing database.")
    require(not target.exists(),"Choose a new destination. Existing databases are never overwritten.")
    target.parent.mkdir(parents=True,exist_ok=True)
    src=sqlite3.connect(source.resolve().as_uri()+"?mode=ro",uri=True)
    try:
        verify(src,legacy)
        target.touch(exist_ok=False,mode=0o600)
        try:
            dest=db_open(target)
            try:
                src.backup(dest)
                dest.execute("DELETE FROM sessions")
                verify(dest,legacy)
            finally:
                dest.close()
        except Exception:
            target.unlink(missing_ok=True)
            raise
    finally:
        src.close()


def auto(path):
    while True:
        today=datetime.now().strftime("%Y-%m-%d")
        target=path.parent/"backups"/(path.stem+"-"+today+".sqlite3")
        if not target.exists():
            try:
                copy_checked(path,target)
                print("Verified daily snapshot",target,flush=True)
            except Exception as e:
                print("Backup failed",str(e),flush=True)
        time.sleep(3600)


def main():
    parser=argparse.ArgumentParser(description="Alder Books, local evaluation server")
    parser.add_argument("--db",type=Path,default=Path.home()/".alder-books"/"books.sqlite3")
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--open",action="store_true",help="Open your default browser")
    ops=parser.add_mutually_exclusive_group()
    ops.add_argument("--backup",type=Path,metavar="NEW_FILE")
    ops.add_argument("--restore",type=Path,metavar="BACKUP")
    ops.add_argument("--verify",action="store_true")
    parser.add_argument("--daily",action="store_true",help="Make one verified backup per day while running")
    args=parser.parse_args()
    os.umask(0o077)
    path=args.db.resolve()
    if args.restore or args.backup:
        copy_checked(args.restore or path,args.backup or path)
        print("Verified copy created. All sessions on the copy are invalid.")
        return
    if args.verify:
        require(path.is_file(),"Database does not exist.")
        db=db_open(path)
        try:
            verify(db)
        finally:
            db.close()
        print("Verified database relations, journal balances and file digests.")
        return
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    init(path)
    from alder.http import server
    with server(path,args.port) as http:
        url=f"http://127.0.0.1:{http.server_port}/"
        print(f"Alder Bookkeeping {VERSION} · local evaluation only · use fictional data",flush=True)
        print(url,"  Press Ctrl+C to stop.",flush=True)
        if args.daily:
            threading.Thread(target=auto,args=(path,),daemon=True).start()
        if args.open:
            webbrowser.open(url)
        http.serve_forever()


if __name__=="__main__":
    try:
        main()
    except (Problem,OSError,sqlite3.Error) as exc:
        raise SystemExit(str(exc))
    except KeyboardInterrupt:
        pass
