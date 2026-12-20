"""Company-level comparison manifest. No names, payloads, credentials, drafts or attachments."""
from collections import defaultdict
from .core import pack,digest,rows,now

def record(c):
    c.allow("Owner")
    out={}
    def add(k,obj):
        out[k]=digest(pack(obj).encode())
    detail=defaultdict(list)
    for line in rows(c.db,"SELECT * FROM lines WHERE book=? ORDER BY id",c.id):
        detail[line["journal"]].append(line)
    for j in rows(c.db,"SELECT * FROM journals WHERE book=? AND sealed=1 ORDER BY id",c.id):
        add("J"+str(j["id"]),[j,detail[j["id"]]])
    for e in c.events():
        add("E"+str(e["id"]),e)
    for m in rows(c.db,"SELECT * FROM matches WHERE book=? ORDER BY line",c.id):
        add("M"+str(m["line"]),m)
    for k,v in c.accounts.items():
        add("A"+k,v)
    add("B"+str(c.id),{k:v for k,v in c.info.items() if k!="role"})
    return dict(format="Alder comparison 1",file=c.db.execute("SELECT identity FROM origin").fetchone()[0],
                book=c.id,created=now(),entries=out)

