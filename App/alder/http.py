"""Same-origin loopback transport. Do not expose this evaluation server to a network."""
import base64
import binascii
import csv
import json
import secrets
import sqlite3
from http.cookies import SimpleCookie
from pathlib import Path
from wsgiref.simple_server import WSGIServer,WSGIRequestHandler,make_server
from socketserver import ThreadingMixIn
from threading import BoundedSemaphore,Lock
from http import HTTPStatus

from .core import Book,Problem,REGIONS,FRAMEWORKS,CURRENCIES,db_open,digest,pack,require,transaction
from .practice import SCENARIOS,alberta
from .identity import current,login,security
from .service import list_books,dispatch
from .workflow import snapshot,download
from .banking import preview
from . import rates

ROOT=Path(__file__).resolve().parents[1]/"web"
TYPES={"html":"text/html","css":"text/css","js":"text/javascript","svg":"image/svg+xml"}
STATIC={"/"+p.name:p for p in ROOT.iterdir() if p.suffix[1:] in TYPES}
HEADERS=[("Cache-Control","no-store"),("X-Content-Type-Options","nosniff"),("X-Frame-Options","DENY"),
         ("Referrer-Policy","no-referrer"),("Cross-Origin-Resource-Policy","same-origin"),
         ("Content-Security-Policy","default-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; connect-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'")]


def api(db,p,token,cookies,port):
    action=p.get("action")
    require(isinstance(action,str),"Select an action.")
    if action in ("setup","login"):
        new_token=login(db,p,action=="setup")
        cookies.append(("Set-Cookie",f"alder{port}={new_token}; HttpOnly; SameSite=Strict; Path=/api; Max-Age=28800"))
        return {"ok":True}
    read=action in rates.READ or action in ("session","state","ledgerWindow","identityRecord","closeReview","purchaseReview","preview","download","combine","workbook")
    with transaction(db,not read):
        user=current(db,token)
        if action=="session":
            if not user:
                return dict(setup=not db.execute("SELECT 1 FROM users").fetchone(),user=None)
            return dict(user=user,books=list_books(db,user["id"]),regions=REGIONS,frameworks=FRAMEWORKS,
                        currencies=CURRENCIES,alberta=alberta.catalog(),training=alberta.training_catalog(),scenarios={k:list(v[:3]) for k,v in SCENARIOS.items()})
        require(user,"Your session ended. Please sign in again.",401)
        uid=user["id"]
        if action in ("transferMap","transferExample","transferCheck","transferApply","transferUndo","transferReport","sageReader"):
            from .transfer import request
            return request(db,uid,p)
        if action=="logout":
            db.execute("DELETE FROM sessions WHERE token=?",(digest(token.encode()),))
            cookies.append(("Set-Cookie",f"alder{port}=; HttpOnly; SameSite=Strict; Path=/api; Max-Age=0"))
            return {}
        if action=="secret":
            return dict(secret=base64.b32encode(secrets.token_bytes(20)).decode())
        if action in ("mfa","password"):
            return security(db,uid,p)
        if read:
            c=Book(db,uid,p.get("book"))
            if action in rates.READ:
                return rates.stage(c,p)
            if action=="workbook":
                from .workbook import export
                return export(c,p)
            if action=="combine":
                from .closing import combine
                return combine(c,p)
            if action=="purchaseReview":
                from .purchases import review
                return review(c,p)
            if action=="closeReview":
                from .closing import readiness
                return readiness(c,p.get("day"),p.get("mode","lock"))
            if action=="identityRecord":
                from .copies import record
                return record(c)
            if action=="ledgerWindow":
                from .windows import window
                return window(c,p)
            if action=="state":
                return snapshot(c,p)
            if action=="download":
                return download(c,p)
            c.write()
            return {"rows":preview(c,p)}
        if action=="journalPreview":
            from .imports import batch
            return batch(Book(db,uid,p.get("book")),p,preview=True)
        if action=="simulate":
            payload=p.get("command")
            require(isinstance(payload,dict) and payload.get("action") in
                    ("journal","issue","settle","reverse","credit","useCredit","asset","depreciate","payroll","remit",
                     "receive","consume","borrow","repay","yearclose","advance","taxpayment","payRun","cancelRun","transfer","postPlan"),"Choose a posting to preview.")
            if payload["action"]=="yearclose":
                require(payload.get("reviewKey"),"Review the cutoff first.")
            c=Book(db,uid,payload.get("book"))
            c.write()
            prior=db.execute("SELECT coalesce(max(id),0) FROM journals WHERE book=?",(c.id,)).fetchone()[0]
            event_revision=db.execute("SELECT coalesce(max(id),0) FROM events WHERE book=?",(c.id,)).fetchone()[0]
            db.execute("SAVEPOINT preview")
            preview_result=dispatch(db,uid,{**payload,"_server_preview":True})
            lines=[dict(row) for row in db.execute("""SELECT j.day,j.memo,l.code,l.amount,a.name FROM journals j
                       JOIN lines l ON l.journal=j.id JOIN accounts a ON a.book=l.book AND a.code=l.code
                       WHERE j.book=? AND j.id>? ORDER BY l.id""",(c.id,prior))]
            other_lines=[]
            if payload["action"]=="advance":
                from .closing import other_book
                other=other_book(c,payload["other"])
                other_lines=[dict(row) for row in db.execute("""SELECT l.code,l.amount,a.name FROM lines l JOIN accounts a
                             ON a.book=l.book AND a.code=l.code WHERE l.book=? AND l.journal=? ORDER BY l.id""",
                             (other.id,preview_result["otherJournal"]))]
            db.execute("ROLLBACK TO preview")
            db.execute("RELEASE preview")
            require(lines,"Request already posted. Reload your ledger.")
            return {"lines":lines,"revision":prior,"eventRevision":event_revision,"otherLines":other_lines,
                    "summary":preview_result.get("summary"),"details":preview_result.get("details")}
        if action in ("lock","yearclose"):
            require(p.get("reviewKey"),"Review the cutoff before signing off.")
        return dispatch(db,uid,p)


def application(path,port):
    command_lock=Lock()
    def app(env,respond):
        status=200
        mime="application/json"
        headers=[]
        try:
            host=f"127.0.0.1:{port}"
            require(env.get("HTTP_HOST")==host,"Use the local address shown by Alder.",403)
            route=env["PATH_INFO"]
            if route=="/":
                route="/index.html"
            if route in STATIC and env["REQUEST_METHOD"]=="GET":
                file=STATIC[route]
                mime=TYPES[file.suffix[1:]]
                body=file.read_bytes()
            else:
                require(route=="/api" and env["REQUEST_METHOD"]=="POST","Unknown route.",404)
                require(env.get("HTTP_ORIGIN")=="http://"+host and env.get("HTTP_X_ALDER")=="1"
                        and env.get("CONTENT_TYPE","").split(";")[0]=="application/json","Use the same local window to submit changes.",403)
                size=int(env.get("CONTENT_LENGTH") or "0")
                require(0<size<=6_000_000,"This request is too large or empty.",413)
                payload=json.loads(env["wsgi.input"].read(size).decode("utf8"))
                require(isinstance(payload,dict),"Send a single JSON object.")
                cookie=SimpleCookie(env.get("HTTP_COOKIE","")).get(f"alder{port}")
                db=db_open(path)
                try:
                    with command_lock:
                        body=pack(api(db,payload,cookie.value if cookie else "",headers,port)).encode()
                finally:
                    db.close()
        except Problem as err:
            status,body=err.status,pack({"error":str(err)}).encode()
        except sqlite3.IntegrityError:
            status,body=409,b'{"error":"Duplicate reference, already matched item or protected record. Check existing entries."}'
        except (ValueError,TypeError,KeyError,OverflowError,RecursionError,binascii.Error,csv.Error):
            status,body=400,b'{"error":"Check the values, file format and required fields. No changes were saved."}'
        except Exception:
            status,body=500,b'{"error":"Unable to finish. Check your book and storage before retrying."}'
        respond(f"{status} {HTTPStatus(status).phrase}",HEADERS+headers+[("Content-Type",mime+"; charset=utf-8"),("Content-Length",str(len(body)))])
        return [body]
    return app


class Handler(WSGIRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(12)

    def log_message(self,*args):
        pass


class LocalServer(ThreadingMixIn,WSGIServer):
    """Allow idle browser connections without blocking API calls. Join workers before backup."""
    daemon_threads=False
    block_on_close=True
    request_queue_size=32

    def __init__(self,*args,**kwargs):
        self.slots=BoundedSemaphore(12)
        super().__init__(*args,**kwargs)

    def process_request(self,request,client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request,client_address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self,request,client_address):
        try:
            super().process_request_thread(request,client_address)
        finally:
            self.slots.release()


def server(path,port):
    http=make_server("127.0.0.1",port,None,server_class=LocalServer,handler_class=Handler)
    http.set_app(application(path,http.server_port))
    return http
