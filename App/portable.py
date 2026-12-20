"""Alder Portable for Windows. All financial files live beside the launcher.
The launcher owns the stdin pipe. End-of-file also requests an orderly shutdown.
"""
from contextlib import closing, contextmanager
from datetime import datetime
from pathlib import Path
from threading import Thread
import msvcrt
import os
import secrets
import sqlite3
import sys

from alder.core import db_open, init, require, Problem
from alder.http import server
from run import verify, copy_checked


ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / "Books"
BACKUPS = ROOT / "Backups"
DB = BOOKS / "Alder.sqlite3"
MARKER = BOOKS / "Ledger.created"


def announce(message):
    try:
        print(message, flush=True)
    except (BrokenPipeError, OSError):
        pass


@contextmanager
def exclusive():
    require(BOOKS.is_dir() and BACKUPS.is_dir(),
            "Extract the entire Alder Portable folder, including Books and Backups, onto writable storage.")
    with (BOOKS / "Alder.lock").open("a+b") as handle:
        handle.seek(0)
        try:
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise Problem("This copy is already running, or the drive cannot lock files. Check the other window.") from exc
        try:
            yield
        finally:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)


def clear_and_verify():
    require(DB.is_file() and DB.stat().st_size > 0, "Books database missing or empty. Restore a verified copy first.")
    with closing(db_open(DB)) as conn:
        verify(conn)
        conn.execute("DELETE FROM sessions")


def prepare():
    if not DB.exists():
        require(not MARKER.exists() and not any(BACKUPS.glob("Alder-*.sqlite3")),
                "The original ledger is missing. Restore a backup before opening this folder again.")
    elif DB.stat().st_size==0:
        raise Problem("Empty books file. Restore a verified backup first.")
    init(DB)
    clear_and_verify()
    if not MARKER.exists():
        MARKER.write_text("The ledger for this folder is Books/Alder.sqlite3. Keep this marker with it.\n",encoding="ascii")
    # Detect a write-protected or full backup directory before the user enters data.
    probe=BACKUPS/("write-check-"+secrets.token_hex(8)+".tmp")
    with probe.open("xb") as stream:
        stream.write(b"ok")
        stream.flush()
        os.fsync(stream.fileno())
    probe.unlink()


def snapshot(manual=False):
    # Build and verify the entire image before replacing today's automatic checkpoint.
    stamp=datetime.now().strftime("%Y-%m-%d")
    if manual:
        stamp += datetime.now().strftime("-%H%M%S-")+secrets.token_hex(3)
    final=BACKUPS/("Alder-"+stamp+".sqlite3")
    temporary=BACKUPS/("creating-"+secrets.token_hex(12)+".tmp")
    copy_checked(DB,temporary)
    with temporary.open("r+b") as stream:
        os.fsync(stream.fileno())
    os.replace(temporary,final)
    return final


def serve():
    with exclusive():
        prepare()
        with server(DB,0) as web:
            worker=Thread(target=web.serve_forever,kwargs={"poll_interval":0.15})
            worker.start()
            try:
                announce("READY http://127.0.0.1:%s/" % web.server_port)
                for line in sys.stdin:
                    command=line.strip()
                    if command=="BACKUP":
                        try:
                            announce("BACKUP "+snapshot(manual=True).name)
                        except (Problem, OSError, sqlite3.Error):
                            announce("WARNING Backup failed. Check drive space and permissions before closing.")
                    elif command=="STOP":
                        break
            finally:
                web.shutdown()
                worker.join()
        clear_and_verify()
        latest=snapshot()
        announce("SAVED "+latest.name)


if __name__=="__main__":
    try:
        serve()
    except Problem as exc:
        announce("ERROR "+str(exc))
        sys.exit(2)
    except (OSError,sqlite3.Error) as exc:
        announce("ERROR Cannot open, verify or save the portable files. Check the drive and its free space. Keep the whole folder intact. "+str(exc))
        sys.exit(3)
    except Exception as exc:
        announce("ERROR The app could not complete safely. Keep the original drive and backup copies. "+type(exc).__name__)
        sys.exit(4)
