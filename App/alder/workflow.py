"""Non-posting workflow and evidence. Documents are never served inline as executable content."""
import base64
import json
from pathlib import Path
import re
from datetime import date
from .core import require, day, field, number, find, rows, digest
from .reports import projections


def workflow(c,p):
    action = p["action"]
    today = date.today().isoformat()
    if action=="task":
        eid=c.event("Task",day(p.get("day")),dict(name=field(p,"name"),owner=field(p,"owner",80,True)))
    elif action=="complete":
        task = c.get(p.get("id"),"Task")
        eid=c.event("Completed",today,dict(note=field(p,"note",150,True)),str(task["id"]),parent=task["id"])
    elif action=="review":
        c.allow("Owner","Reviewer")
        j = number(p.get("id"))
        source = find(c.db,"SELECT actor FROM journals WHERE book=? AND id=? AND sealed=1",c.id,j)
        require(source["actor"]!=c.user,"Independent review requires a different user.")
        eid=c.event("Review",today,dict(note=field(p,"note")),str(j),journal=j)
    else:
        name = field(p,"name",120)
        require(re.fullmatch(r"[\w .()-]+\.(?:pdf|png|jpg|jpeg)",name,re.I),"Use a simple PDF, PNG or JPEG filename.")
        encoded = p.get("bytes")
        require(isinstance(encoded,str) and len(encoded)<5700000, "Select a file up to 4 MiB.")
        try:
            blob = base64.b64decode(encoded,validate=True)
        except ValueError:
            require(False,"Cannot read this file. Pick the original receipt and try again.")
        ext = name.rsplit(".",1)[1].lower()
        require(len(blob)<=4194304 and blob.startswith({"png":b"\x89PNG\r\n\x1a\n","jpg":b"\xff\xd8\xff","jpeg":b"\xff\xd8\xff","pdf":b"%PDF-"}[ext]),
                "The extension and file signature must agree. Maximum size is 4 MiB.")
        if action=="purchaseReceipt":
            from .purchases import link_receipt
            purchase=link_receipt(c,p,blob)
            j,parent,kind=purchase["journal"],purchase["id"],"File"
        elif action=="personnelFile":
            from .staff import check
            check(c)
            parent=c.get(p.get("id"),"Employee")["id"]
            j,kind=None,"Personnel file"
        else:
            parent,kind=None,"File"
            j=number(p.get("journal"))
            find(c.db,"SELECT id FROM journals WHERE book=? AND id=? AND sealed=1",c.id,j)
        version=1+sum(e["journal"]==j and (j is not None or e["parent"]==parent)
                      and e["data"]["name"]==name for e in c.events(kind))
        category="Receipt" if action=="purchaseReceipt" else field(p,"category",70)
        data=dict(name=name,category=category,size=len(blob),sha256=digest(blob),version=version)
        if action=="purchaseReceipt":
            data.update(document=parent,purchaseRef=purchase["ref"],resolvedDraft=bool(p.get("workId")))
        eid=c.event(kind,today,data,journal=j,parent=parent)
        c.db.execute("INSERT INTO files VALUES(?,?)",(eid,blob))
        if action=="purchaseReceipt":
            c.audit("Receipt linked",f"{purchase['kind']} {purchase['ref']} · J{j} · file #{eid} · no posting")
            return {"event":eid,"document":parent,"journal":j}
    return {"event":eid}


def download(c,p):
    e = c.get(p.get("id"),"File","Personnel file")
    if e["kind"]=="Personnel file":
        from .staff import check
        check(c)
    blob = find(c.db,"SELECT content FROM files WHERE event=?",e["id"])["content"]
    require(digest(blob)==e["data"]["sha256"],"File integrity check failed. Restore a verified copy.",500)
    return dict(name=e["data"]["name"],bytes=base64.b64encode(blob).decode("ascii"))


def snapshot(c,p):
    from .practice import lessons
    from .operations import DEDUCTIONS,EMPLOYER
    from .trade import NO_TAX,TAX_TYPES
    from .service import trial, ledger
    country = c.info["country"]
    report = projections(c,p.get("start"),p.get("end"))
    events=c.events()
    people=rows(c.db,"SELECT u.name,m.role,u.id FROM members m JOIN users u ON m.actor=u.id WHERE m.book=?",c.id)
    audit=rows(c.db,"""SELECT a.id,a.stamp,a.action,a.detail,u.name FROM audit a JOIN users u ON u.id=a.actor
                         WHERE a.book=? ORDER BY a.id DESC""",c.id)
    ca_reference=json.loads(Path(__file__).with_name("ca_reference.json").read_text(encoding="utf8")) if country=="CA" else None
    from . import rates,cheques,unfinished,banking
    from .plans import state as plan_state
    from .staff import expose, PRIVATE
    events,staff_data=expose(c,events,people,report,p["start"],p["end"])
    if not staff_data["staffAccess"]:
        audit=[item for item in audit if item["action"] not in PRIVATE]
    checks=cheques.visible(c,events,report,p["start"],p["end"])
    from .alberta import progress
    from .practice_pay import current
    from .corrections import matches
    from .safety import conflicts,charges
    imported=c.db.execute("SELECT 1 FROM transfers WHERE book=? AND owner=? AND undone IS NULL",(c.id,c.user)).fetchone()
    return {"transferred":bool(imported),**report,**staff_data,"origin":c.db.execute("SELECT identity FROM origin").fetchone()[0] if c.info["role"]=="Owner" else "", "exercise":progress(c,events),"payday":current(c,events) if staff_data["staffAccess"] else None,"instruments":cheques.instruments(c),"duplicateBills":list(conflicts(events)),"charges":list(charges(c,events,date.today().isoformat())),"bankOpen":banking.open_rows(c,events),"unfinished":unfinished.visible(c),"cheques":checks,"rates":rates.info(events) if country=="CA" else None,"plans":list(plan_state(events).values()),"caReference":ca_reference,"book":c.info,"accounts":list(c.accounts.values()),"lines":ledger(c),"events":events,
            "members":people,"audit":audit,"balances":trial(c),"matches":matches(c),
            "lessons":lessons(c,events) if c.info["practice"] else [],
            "employee":DEDUCTIONS[country],"employer":EMPLOYER[country],"treatments":NO_TAX[country],"taxTypes":TAX_TYPES[country]}
