"""Staged, all-or-nothing CSV journal import using the normal ledger validator."""
import csv
import io
from .core import require, field, day, money, digest, pack


HEADER="reference,date,kind,description,account,debit,credit,dimension"


def parse(p):
    content=p.get("csv")
    require(isinstance(content,str) and 0<len(content)<=500000,"Import up to 500 KB of CSV at a time.")
    reader=csv.DictReader(io.StringIO(content.lstrip("\ufeff")),strict=True)
    require(reader.fieldnames==HEADER.split(","),"Use the exact journal template header and column order.")
    groups={}
    for n,r in enumerate(reader,2):
        require(n<=501 and None not in r and None not in r.values(),f"Check column count on line {n}. Limit 500 data rows.")
        key=field(r,"reference",50)
        head=dict(day=day(r["date"]),kind=field(r,"kind",32),memo=field(r,"description",90))
        data=groups.setdefault(key,{**head,"lines":[]})
        require(all(data[k]==v for k,v in head.items()),f"Reference {key} has inconsistent dates, types or descriptions.")
        data["lines"].append(dict(code=r["account"].strip(),debit=r["debit"].strip(),credit=r["credit"].strip(),tag=r["dimension"].strip()))
    require(groups,"No journal lines found.")
    return groups


def batch(c,p,preview=False):
    c.write()
    seen={x["ref"].casefold():x["data"]["digest"] for x in c.events("Imported journal")}
    result=[]
    if preview:
        c.db.execute("SAVEPOINT batch_check")
    for ref,entry in parse(p).items():
        key=ref.casefold()
        entry["memo"]=ref+" · "+entry["memo"]
        fingerprint=digest(pack(entry).encode())
        duplicate=key in seen
        if duplicate:
            require(seen[key]==fingerprint,"A different journal already has import reference "+ref+".")
        else:
            j=c.manual(entry)
            c.event("Imported journal",entry["day"],{"digest":fingerprint},ref,j)
            seen[key]=fingerprint
        result.append(dict(day=entry["day"],ref=ref,memo=entry["memo"],
                           amount=sum(money(l["debit"] or "0",zero=True) for l in entry["lines"]),
                           duplicate=duplicate))
    if preview:
        c.db.execute("ROLLBACK TO batch_check")
        c.db.execute("RELEASE batch_check")
    return {"rows":result,"added":sum(not x["duplicate"] for x in result)}

