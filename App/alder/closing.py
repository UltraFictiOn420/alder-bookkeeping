"""Fiscal close, related-party advances and management combinations."""
from datetime import date, timedelta
import secrets
from .core import Book, day, field, money, require
from .service import trial


def fiscal_close(c,p):
    c.allow("Owner")
    end=day(p.get("day"))
    following=date.fromisoformat(end)+timedelta(days=1)
    require(end<=date.today().isoformat() and following.day==1 and following.month==c.info["config"]["fiscal"],
            "Select a completed fiscal year-end, immediately before the first fiscal month.")
    require(p.get("confirm")=="CLOSE","Type CLOSE to transfer all open earnings and lock through year-end.")
    require_ready(c,end,p)
    guard_lock(c,(date.fromisoformat(end)-timedelta(days=1)).isoformat())
    balances=trial(c,end)
    lines=[(k,-v) for k,v in balances.items() if v and c.accounts[k]["kind"] in ("Revenue","Expense")]
    require(lines,"There are no unclosed income or expense balances.")
    result=sum(v for k,v in lines)
    if result:
        lines.append(("3100",-result))
    j=c.post(end,"Transfer unclosed income and expenses to retained earnings","Closing",lines)
    c.event("Year close",end,dict(earnings=result),end,j)
    c.db.execute("UPDATE books SET locked=? WHERE id=?",(end,c.id))
    c.audit("Year-end lock",end)
    return {"journal":j}


def other_book(c,ident):
    c.allow("Owner")
    other=Book(c.db,c.user,ident)
    other.allow("Owner")
    require(c.id!=other.id and not c.info["practice"] and not other.info["practice"],
            "Select two distinct client ledgers. Practice records are excluded.")
    require(c.info["currency"]==other.info["currency"],"A combined view needs matching functional currencies.")
    return other


def advance(c,p):
    other=other_book(c,p.get("other"))
    amount=money(p.get("amount"))
    when=day(p.get("day"))
    ref=field(p,"ref",60)
    memo=field(p,"memo",100)
    a=c.post(when,ref+" · Advance to "+other.info["name"]+" · "+memo,"Intercompany",
             [("1150",amount),("1000",-amount)])
    b=other.post(when,ref+" · Advance from "+c.info["name"]+" · "+memo,"Intercompany",
                 [("1000",amount),("2050",-amount)])
    pair=secrets.token_hex(16)
    for source,target,j,sign in [(c,other,a,1),(other,c,b,-1)]:
        source.event("Advance",when,dict(other=target.id,amount=amount*sign,pair=pair),ref,j)
    return {"journal":a,"otherJournal":b}


def combine(c,p):
    other=other_book(c,p.get("other"))
    end=day(p.get("end"))
    first,second=trial(c,end),trial(other,end)
    balances={}
    for entity,target in [(c,other),(other,c)]:
        balances[entity.id]={x["data"]["pair"]:x["data"]["amount"] for x in entity.events("Advance")
                             if x["day"]<=end and x["data"]["other"]==target.id}
    a,b=balances[c.id],balances[other.id]
    require(a=={k:-v for k,v in b.items()},"The two books have unmatched advances. Review the pair first.")
    eliminate=sum(abs(v) for v in a.values())
    items=[]
    for code in sorted(set(first)|set(second)):
        x,y=first.get(code,0),second.get(code,0)
        if code in c.accounts and code in other.accounts:
            left,right=c.accounts[code],other.accounts[code]
            require(left["kind"]==right["kind"] and (left["name"]==right["name"] or code in ("1000","1300","2100")),
                    f"Map account {code} consistently before combining these books.")
        adj={"1150":-eliminate,"2050":eliminate}.get(code,0)
        if x or y:
            items.append([code,(c.accounts.get(code) or other.accounts[code])["name"],x,y,adj,x+y+adj])
    require(sum(r[-1] for r in items)==0,"Combined ledger did not balance.")
    return dict(rows=items,pairs=len(a),name=other.info["name"],eliminated=eliminate)


def tax_history(c,cutoff="9999-12-31"):
    owed=credit=0
    for when,pay,rec in c.db.execute("""SELECT j.day,
            sum(CASE WHEN l.code='2100' THEN -l.amount ELSE 0 END),
            sum(CASE WHEN l.code='1300' THEN l.amount ELSE 0 END)
            FROM lines l JOIN journals j ON j.id=l.journal AND j.book=l.book
            WHERE l.book=? AND l.code IN ('2100','1300') AND j.sealed=1 AND j.day<=?
            GROUP BY j.day ORDER BY j.day""",(c.id,cutoff)):
        owed+=pay
        credit+=rec
        yield when,owed,credit if c.info["country"]=="CA" else 0


def tax_settlement(c,p):
    from .core import decimal_text
    c.allow("Owner","Reviewer")
    when=day(p.get("day"))
    ref=field(p,"ref",60)
    amount=money(p.get("amount"),zero=True)
    recovery=money(p.get("recovery","0"),zero=True)
    require(amount+recovery>0,"Enter cash paid or input tax applied.")
    require(not recovery or c.info["country"]=="CA","This jurisdiction has no Canadian input tax control.")
    limits=[(when,0,0)]
    for d,owed,credit in tax_history(c):
        if d<=when:limits[0]=(when,owed,credit)
        else:limits.append((d,owed,credit))
    for d,owed,credit in limits:
        require(amount+recovery<=owed and (not recovery or recovery<=credit),
            f"Tax already used or unavailable on {d}. Payable {decimal_text(owed)}, recoverable {decimal_text(credit)}. Check later remittances.")
    lines=[("2100",amount+recovery)]
    if amount:
        lines.append((c.account(p.get("bank"),controls=["bank"]),-amount))
    if recovery:
        lines.append(("1300",-recovery))
    j=c.post(when,ref+" · "+field(p,"memo"),"Tax remittance",lines)
    c.event("Tax remittance",when,dict(amount=amount,recovery=recovery),ref,j)
    return {"journal":j}


def guard_lock(c,cutoff):
    """Never let an ordinary lock strand a required close, even across multiple years."""
    from collections import defaultdict
    month=int(c.info["config"]["fiscal"])
    entries=c.db.execute("""SELECT j.day,l.code,sum(l.amount) AS amount
        FROM journals j JOIN lines l ON l.journal=j.id AND l.book=j.book
        JOIN accounts a ON a.code=l.code AND a.book=l.book
        WHERE j.book=? AND j.sealed=1 AND j.day<=? AND a.kind IN ('Revenue','Expense')
        GROUP BY j.day,l.code ORDER BY j.day""",(c.id,cutoff))
    years=defaultdict(lambda:defaultdict(int))
    for row in entries:
        dt=date.fromisoformat(row["day"])
        end=(date(dt.year+int(dt.month>=month),month,1)-timedelta(days=1)).isoformat()
        years[end][row["code"]]+=row["amount"]
    balances=defaultdict(int)
    for end,activity in sorted(years.items()):
        for code,value in activity.items():
            balances[code]+=value
        if c.info["locked"]<end<=cutoff and any(balances.values()):
            raise_lock="Year-end "+end+" has unclosed income or expenses. Open Review and use Year-end closing first, or lock only through an earlier date."
            require(False,raise_lock)



def readiness(c,cutoff,mode="review"):
    """One cutoff, identical checks for the preview and both commit paths."""
    from . import staff,banking
    from .core import rows
    cutoff=day(cutoff)
    events=c.events()
    people,hours,_=staff.state(events)
    waiting=[t for t in hours.values() if t["status"]=="Pending" and t["day"]<=cutoff]
    access=staff.permitted(c)
    bank=[r for r in banking.open_rows(c,events) if r["day"]<=cutoff and not r["excluded"]]
    done={e["parent"] for e in events if e["kind"]=="Completed"}
    tasks=[dict(day=e["day"],name=e["data"]["name"],owner=e["data"]["owner"])
           for e in events if e["kind"]=="Task" and e["id"] not in done and e["day"]<=cutoff]
    reviews=rows(c.db,"""SELECT u.name AS author,count(*) AS n FROM journals j JOIN users u ON j.actor=u.id
        WHERE j.book=? AND j.sealed=1 AND j.day<=? AND NOT EXISTS
        (SELECT 1 FROM events e WHERE e.book=j.book AND e.kind='Review' AND e.journal=j.id)
        GROUP BY u.name ORDER BY u.name""",c.id,cutoff)
    result=dict(cutoff=cutoff,timeCount=len(waiting),bankCount=len(bank),blocked=bool(waiting or bank),
        time=[dict(id=t["id"],day=t["day"],employee=people[t["staff"]]["code"],
                   hours=sum(t[k] for k in staff.WORK),locked=t["day"]<=c.info["locked"]) for t in waiting] if access else [],
        bank=bank,tasks=tasks,reviews=reviews,locked=c.info["locked"])


    from .safety import close_details,bind
    result.update(close_details(c,events,cutoff,access,mode))
    result["blocked"]=bool(result["blocked"] or result["charges"] or result["deficitCount"] or result["plans"] or result["duplicates"] or result["priorYear"])
    history=list(tax_history(c,cutoff))
    paid={e["day"] for e in events if e["kind"]=="Tax remittance" and e["day"]<=cutoff}
    result["taxAlerts"]=[dict(day=d,payable=a,recovery=b) for d,a,b in history
            if (d in paid or d==history[-1][0]) and (a<0 or b<0)]
    result["blocked"]=bool(result["blocked"] or result["taxAlerts"])
    bind(c,result,events,mode)
    return result


def require_ready(c,cutoff,p):
    from .safety import sign
    check=readiness(c,cutoff,p["action"])
    if check["blocked"]:
        issues=[]
        if check["timeCount"]:
            issues.append(f'{check["timeCount"]} pending time record(s) for payroll review')
        if check["bankCount"]:
            issues.append(f'{check["bankCount"]} unmatched statement row(s) in Banking')
        require(not issues,"Cannot close through "+cutoff+". Resolve "+" and ".join(issues)+" first.",409)
    require(not check["taxAlerts"],"Tax controls show an excess payment or recovery. Review Tax controls before closing.",409)
    sign(c,check,p)
