"""Read-only large-book opening view. Every request authorizes the book anew."""
from .core import day, number, choice, require, rows, field
from .staff import PRIVATE, permitted


def window(c,p):
    first,last=day(p.get("start")),day(p.get("end"))
    require(first<=last,"Choose dates in order.")
    mode=choice(p.get("mode"),("ledger","audit"))
    order=choice(p.get("direction","desc"),("asc","desc"))
    page=number(p.get("page",1),10000000)
    term=field(p,"term",120,True)
    staff=permitted(c)
    tail=c.db.execute("SELECT coalesce(max(id),0) FROM audit WHERE book=?",(c.id,)).fetchone()[0]
    revision=f"{c.id}/{tail}/{int(staff)}"
    require(page==1 or revision==p.get("revision"),"These books changed. Refresh from the first page.",409)
    result=dict(revision=revision)
    if page==1:
        summary=rows(c.db,"""SELECT l.code,sum(l.amount) balance,
            sum(CASE WHEN j.day>=? AND j.kind!='Closing' THEN l.amount ELSE 0 END) activity
            FROM lines l JOIN journals j ON j.id=l.journal AND j.book=l.book
            WHERE l.book=? AND j.sealed=1 AND j.day<=? GROUP BY l.code""",first,c.id,last)
        require(sum(r["balance"] for r in summary)==sum(r["activity"] for r in summary)==0,"Ledger control failed.",500)
        result.update(bank=sum(r["balance"] for r in summary if c.accounts[r["code"]]["control"]=="bank"),
            income=-sum(r["activity"] for r in summary if c.accounts[r["code"]]["kind"] in ("Revenue","Expense")),
            debit=sum(max(r["balance"],0) for r in summary),credit=-sum(min(r["balance"],0) for r in summary))
    if mode=="ledger":
        cols="j.day,l.journal,j.memo,l.code,l.tag,l.amount"
        rel=""" FROM journals j JOIN lines l ON l.book=j.book AND l.journal=j.id
            WHERE j.book=? AND j.sealed=1 AND j.day BETWEEN ? AND ?"""
        params=[c.id,first,last]
        if term:
            rel+=" AND instr(lower(j.memo||' '||l.code||' '||l.tag||' J'||j.id),lower(?))>0"
            params.append(term)
        sort=f"j.day {order},j.id {order},l.id {order}"
    else:
        cols="a.id,a.stamp,u.name,a.action,a.detail"
        rel=" FROM audit a JOIN users u ON a.actor=u.id WHERE a.book=?"
        params=[c.id]
        if not staff:
            rel+=" AND a.action NOT IN ("+",".join("?" for _ in PRIVATE)+")"
            params.extend(sorted(PRIVATE))
        if term:
            rel+=" AND instr(lower(a.action||' '||a.detail||' '||u.name),lower(?))>0"
            params.append(term)
        sort="a.id "+order
    result["rows"]=rows(c.db,"SELECT "+cols+rel+" ORDER BY "+sort+" LIMIT 101 OFFSET ?",*params,(page-1)*100)
    result["more"]=len(result["rows"])>100
    result["rows"]=result["rows"][:100]
    return result
