"""Local identities, session digests, optional authenticator codes and company grants."""
import base64
import hashlib
import hmac
import re
import secrets
import time

from .core import Problem, choice, digest, field, find, number, require, rows, transaction


def username(p):
    name = field(p, "name", 64).lower()
    require(re.fullmatch(r"[a-z0-9][a-z0-9._@+-]{2,63}", name), "Use 3–64 letters, digits or . _ @ + - for your login.")
    return name


def password(p, stored=None):
    value = p.get("password")
    require(isinstance(value,str) and 12 <= len(value) <= 256 and value.strip(), "Use a passphrase of 12 to 256 characters.")
    salt = stored.partition("$")[0] if stored else secrets.token_hex(16)
    result = hashlib.pbkdf2_hmac("sha256", value.encode(), bytes.fromhex(salt), 600000)
    return salt+"$"+result.hex()


def otp(secret, tick):
    raw = hmac.digest(base64.b32decode(secret), tick.to_bytes(8,"big"), "sha1")
    start = raw[-1] & 15
    return f"{(int.from_bytes(raw[start:start+4],'big') & 0x7fffffff)%1000000:06}"


def valid_tick(secret, code, previous=-1):
    tick = int(time.time())//30
    for i in (tick, tick-1, tick+1):
        if i>previous and hmac.compare_digest(otp(secret,i).encode(),str(code).encode()):
            return i
    return None


def login(db, p, setup=False):
    name, ts = username(p), int(time.time())
    with transaction(db):
        db.execute("DELETE FROM failures WHERE at<?",(ts-600,))
        db.execute("DELETE FROM sessions WHERE expires<=?",(ts,))
        if setup:
            require(not db.execute("SELECT 1 FROM users").fetchone(), "This installation already has an owner.", 403)
            db.execute("INSERT INTO users(name,password) VALUES(?,?)",(name,password(p)))
        count = db.execute("SELECT count(*) FROM failures WHERE login=?",(name,)).fetchone()[0]
        require(count<8 and db.execute("SELECT count(*) FROM failures").fetchone()[0]<60,
                "Too many attempts. Wait ten minutes and try again.",429)
        row = db.execute("SELECT * FROM users WHERE name=?",(name,)).fetchone()
        check = password(p, row["password"] if row else None)
        ok = row and hmac.compare_digest(row["password"],check)
        if ok and row["mfa"]:
            tick = valid_tick(row["mfa"],p.get("otp"),row["counter"])
            ok = tick is not None
            if ok:
                db.execute("UPDATE users SET counter=? WHERE id=?",(tick,row["id"]))
        if ok:
            token = secrets.token_urlsafe(32)
            db.execute("DELETE FROM failures WHERE login=?",(name,))
            db.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(token.encode()),row["id"],ts+28800))
            return token
        db.execute("INSERT INTO failures VALUES(?,?)",(name,ts))
    raise Problem("Check your login, passphrase and any authenticator code.",401)


def current(db, token):
    row = db.execute("""SELECT u.id,u.name,u.mfa IS NOT NULL AS protected FROM users u JOIN sessions s
                      ON u.id=s.actor WHERE s.token=? AND s.expires>?""",(digest(token.encode()),int(time.time()))).fetchone()
    return dict(row) if row else None


def security(db, user, p):
    row = find(db,"SELECT * FROM users WHERE id=?",user)
    require(hmac.compare_digest(row["password"],password(p,row["password"])), "Check your current password.",403)
    if p["action"]=="mfa":
        require(not row["mfa"], "An authenticator is already active.")
        secret = field(p,"secret")
        require(re.fullmatch("[A-Z2-7]{32}",secret),"Check the authenticator secret.")
        tick = valid_tick(secret,p.get("otp"))
        require(tick is not None,"Check the six-digit code and your device clock.")
        db.execute("UPDATE users SET mfa=?, counter=? WHERE id=?",(secret,tick,user))
    else:
        db.execute("UPDATE users SET password=? WHERE id=?",(password({"password":p.get("new")}),user))
    db.execute("DELETE FROM sessions WHERE actor=?",(user,))
    return {"signedOut": True}


def membership(c, p):
    c.allow("Owner")
    require(not c.info["practice"],"Practice books are private.")
    name = username(p)
    role = choice(p.get("role"), ["Bookkeeper","Reviewer","Viewer","Remove"], "role")
    row = c.db.execute("SELECT id FROM users WHERE name=?",(name,)).fetchone()
    if not row:
        require(role!="Remove","No matching member.")
        target = c.db.execute("INSERT INTO users(name,password) VALUES(?,?)",(name,password(p))).lastrowid
    else:
        target = row["id"]
        require(not p.get("password"),"This login exists. Leave the initial password blank to grant access.")
    require(target != c.user,"The owner's own grant cannot be changed here.")
    from .staff import grant,permitted
    if permitted(c,target):
        grant(c,target,False)
    c.db.execute("DELETE FROM members WHERE actor=? AND book=?",(target,c.id))
    if role!="Remove":
        c.db.execute("INSERT INTO members VALUES(?,?,?)",(c.id,target,role))
    c.audit("Membership",name+" · "+role)

