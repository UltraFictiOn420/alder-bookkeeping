"""Single application boundary for local and HTTP callers."""
import re
import json
import sqlite3
from datetime import date

from .core import (Book, Problem, choice, day, digest, field,
                   new_book, number, pack, require, rows, transaction)
from .identity import membership


def list_books(db, uid):
    return rows(db,"""SELECT b.id,b.name,b.country,b.region,b.currency,b.practice,b.locked,m.role,
                   EXISTS(SELECT 1 FROM lines l WHERE l.book=b.id LIMIT 1 OFFSET 19999) AS large
                   FROM books b JOIN members m ON b.id=m.book WHERE m.actor=? AND b.archived=0 ORDER BY b.id""",uid)


def foundation(c, p):
    a = p["action"]
    if a=="journal":
        if "workId" in p:
            from .unfinished import finish
            finish(c,p,"Journal")
        return {"journal":c.manual(p)}
    if a=="reverse":
        from .cheques import require_voided
        require_voided(c,number(p.get("id")))
        return {"journal":c.reverse(p)}
    if a=="account":
        code = field(p,"code",12)
        require(re.fullmatch("[0-9]{3,12}",code),"Enter a unique account code of 3–12 digits.")
        kind = choice(p.get("kind"),["Asset","Liability","Equity","Revenue","Expense"])
        role = choice(p.get("control",""), ["","bank","card"])
        require(not role or (kind,role) in (("Asset","bank"),("Liability","card")),"Use an asset for a bank or a liability for a card.")
        name = field(p,"name",80)
        c.db.execute("INSERT INTO accounts VALUES(?,?,?,?,?)",(c.id,code,name,kind,role))
        c.audit("New account",code+" · "+name)
    elif a=="lock":
        c.allow("Owner")
        cutoff = day(p.get("day"))
        require(c.info["locked"] < cutoff <= date.today().isoformat(),"Move the lock forward through today at most.")
        from .closing import guard_lock,require_ready
        require_ready(c,cutoff,p)
        guard_lock(c,cutoff)
        require(p.get("confirm")=="LOCK", "Type LOCK to confirm the permanent cutoff.")
        c.db.execute("UPDATE books SET locked=? WHERE id=?", (cutoff,c.id))
        c.audit("Locked through",cutoff)
    elif a=="member":
        membership(c,p)
    else:
        raise Problem("Unknown command.")
    return {}


def dispatch(db, uid, p):
    """Execute inside a write transaction. The caller supplies the authenticated user."""
    action = field(p,"action",40)
    key = field(p,"request",80)
    require(re.fullmatch(r"[a-zA-Z0-9_-]{12,80}",key), "Supply a unique request identifier.")
    book = 0 if action in ("create","practice") else number(p.get("book"))
    c = Book(db,uid,book) if book else None
    from . import staff,commerce,plans,rates,cheques,unfinished
    if c:
        c.write()
        if action in staff.ACTIONS or action in ("personnelFile","payroll","remit"):
            staff.check(c)
    signature = digest(pack({k:v for k,v in p.items() if k!="password"}).encode())
    existing = db.execute("SELECT * FROM receipts WHERE actor=? AND book=? AND request=?",(uid,book,key)).fetchone()
    if existing:
        require(existing["digest"]==signature,"This request ID was already used for different information.",409)
        return json.loads(existing["result"])
    if action=="yearclose" and p.get("reviewKey"):
        p={k:v for k,v in p.items() if k not in ("eventRevision","revision")}
    if c and "eventRevision" in p:
        latest=db.execute("SELECT coalesce(max(id),0) FROM events WHERE book=?",(c.id,)).fetchone()[0]
        require(p["eventRevision"]==latest,"A source record changed. Check your inputs and review again.",409)
    if c and "revision" in p:
        revision=db.execute("SELECT coalesce(max(id),0) FROM journals WHERE book=?",(c.id,)).fetchone()[0]
        require(p["revision"]==revision, "This ledger changed. Review the transaction again.",409)
    if action=="saveWork":
        result=unfinished.save(c,p)
    elif action=="discardWork":
        result=unfinished.finish(c,p)
    elif action in staff.ACTIONS:
        result=staff.dispatch(c,p)
        if not p.get("_server_preview"):
            result.pop("details",None)
            result.pop("summary",None)
    elif action in cheques.ACTIONS:
        result=cheques.dispatch(c,p)
    elif action in rates.ACTIONS:
        result=rates.dispatch(c,p)
    elif action in plans.ACTIONS:
        result=plans.dispatch(c,p)
    elif action in commerce.ACTIONS:
        result=commerce.dispatch(c,p)
    elif action=="create":
        result = {"book":new_book(db,uid,p).id}
    elif action in ("yearclose","advance","taxpayment"):
        from .closing import fiscal_close,advance,tax_settlement
        result={"yearclose":fiscal_close,"advance":advance,"taxpayment":tax_settlement}[action](c,p)
    elif action=="practiceNext":
        from .practice_pay import advance as next_period
        result=next_period(c,p)
    elif action=="fieldExercise":
        from .alberta import assess
        result=assess(c,p)
    elif action in ("practice","reset","answer"):
        from .practice import practice, answer
        result = answer(c,p) if action=="answer" else practice(db,uid,p,c)
    elif action in ("contact","rule","approve","issue","settle","credit"):
        from .trade import trade
        if action=="issue" and "workId" in p:
            unfinished.finish(c,p,p.get("kind"))
        result = trade(c,p)
    elif action in ("movePayment","swapMatches","useCredit"):
        from .corrections import move,swap,dispose
        result={"movePayment":move,"swapMatches":swap,"useCredit":dispose}[action](c,p)
    elif action=="journalImport":
        from .imports import batch
        result=batch(c,p)
    elif action=="scheduleCharges":
        from .safety import catch_up
        result=catch_up(c,p)
    elif action=="bankReview":
        from .banking import review
        result=review(c,p)
    elif action in ("import","reconcile","recoverBank"):
        from .banking import banking
        result = banking(c,p)
    elif action in ("payroll","remit","receive","consume","asset","depreciate","borrow","repay","budget"):
        from .operations import operate
        result = operate(c,p)
    elif action in ("task","complete","review","upload","purchaseReceipt","personnelFile"):
        from .workflow import workflow
        result = workflow(c,p)
    else:
        result = foundation(c,p)
    db.execute("INSERT INTO receipts VALUES(?,?,?,?,?)",(uid,book,key,signature,pack(result)))
    return result


def command(db,uid,p):
    try:
        with transaction(db):
            return dispatch(db,uid,p)
    except sqlite3.IntegrityError as exc:
        raise Problem("Duplicate reference or a protected record. Check existing entries before retrying.",409) from exc


def ledger(c, end="9999-12-31"):
    return rows(c.db,"""SELECT l.id,l.journal,l.code,l.amount,l.tag,j.day,j.kind,j.memo,j.reversal,j.stamp,u.name AS author
              FROM lines l JOIN journals j ON j.id=l.journal JOIN users u ON u.id=j.actor
              WHERE l.book=? AND j.sealed=1 AND j.day<=? ORDER BY j.day,j.id,l.id""",c.id,end)


def trial(c,end="9999-12-31"):
    totals = {k:0 for k in c.accounts}
    for code,total in c.db.execute("""SELECT l.code,sum(l.amount) FROM lines l JOIN journals j
            ON j.id=l.journal AND j.book=l.book WHERE l.book=? AND j.sealed=1 AND j.day<=? GROUP BY l.code""",(c.id,end)):
        totals[code]=total
    require(sum(totals.values())==0, "Ledger control failed. Stop and verify the backup.",500)
    return totals
