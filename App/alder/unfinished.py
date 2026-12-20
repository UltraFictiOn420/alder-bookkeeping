"""Private, editable work in progress. No postings until the ordinary issue workflow."""
import json
import uuid
from .core import choice, field, number, pack, require, now

FIELDS = set("amount code contact ref day due bank memo currency rate quote tax evidence recover tag kind cursor position dueMode".split())
ITEMS = set("item code qty price discount debit credit".split())


def available(c):
    return c.db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='unfinished'").fetchone()


def visible(c):
    if c.info["role"]=="Viewer" or not available(c):
        return []
    query = "SELECT id,rev,stamp,payload FROM unfinished WHERE book=? AND actor=? ORDER BY stamp DESC,rowid DESC"
    return [dict(workId=i,workRevision=r,saved=stamp,**json.loads(body))
            for i,r,stamp,body in c.db.execute(query,(c.id,c.user))]


def clean(raw,allowed):
    require(type(raw) is dict and set(raw)<=allowed,"Unexpected fields in this draft.")
    require(all(type(v) is str and len(v)<=1500 and "\x00" not in v for v in raw.values()),
            "Each draft field must contain at most 1,500 characters.")
    return raw


def finish(c,p,kind=None):
    ident=field(p,"workId",64)
    rev=number(p.get("workRevision"))
    if kind:
        require(any(item["workId"]==ident and item["kind"]==kind for item in visible(c)),"This draft changed or was already posted.",409)
    require(available(c) and c.db.execute(
        "DELETE FROM unfinished WHERE book=? AND actor=? AND id=? AND rev=?",
        (c.id,c.user,ident,rev)).rowcount==1,
        "This draft changed or was already posted. Reopen it before continuing.",409)
    return {"removed":ident}


def save(c,p):
    kind=choice(p.get("kind"),["Invoice","Bill","Expense","Journal"],"document")
    items=p.get("items")
    require(type(items) is list and len(items)<=(100 if kind=="Journal" else 60),"Use at most 100 journal lines or 60 document lines.")
    body=pack(dict(kind=kind,fields=clean(p.get("fields"),FIELDS),items=[clean(x,ITEMS) for x in items]))
    require(len(body.encode())<=65536,"Shorten this draft to 64 KB.")
    if p.get("workId"):
        ident=finish(c,p)["removed"]
        rev=number(p["workRevision"])+1
    else:
        require(len(visible(c))<30,"Finish or discard one of your 30 unfinished documents first.")
        ident,rev=uuid.uuid4().hex,1
        c.db.execute("""CREATE TABLE IF NOT EXISTS unfinished(
            book INTEGER NOT NULL REFERENCES books(id), actor INTEGER NOT NULL REFERENCES users(id),
            id TEXT NOT NULL, rev INTEGER NOT NULL, stamp TEXT NOT NULL, payload TEXT NOT NULL,
            PRIMARY KEY(book,actor,id))""")
    c.db.execute("INSERT INTO unfinished VALUES(?,?,?,?,?,?)",(c.id,c.user,ident,rev,now(),body))
    return dict(workId=ident,workRevision=rev)
