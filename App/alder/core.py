"""Ledger kernel. Signed integer minor units are debit-positive."""
import hashlib
import json
import re
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

REGIONS = {"CA": "AB BC MB NB NL NS NT NU ON PE QC SK YT".split(),
           "US": "AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()}
FRAMEWORKS = {"CA": ["ASPE", "IFRS", "ASNPO", "PSAS"], "US": ["US GAAP", "US nonprofit", "GASB"]}
CURRENCIES = ["CAD", "USD", "EUR", "GBP", "AUD", "NZD", "CHF", "MXN"]
MAX = 999_999_999_999


class Problem(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def require(condition, message, status=400):
    if not condition:
        raise Problem(message, status)


def field(d, key, limit=150, optional=False):
    value = d.get(key, "")
    require(isinstance(value, str), f"Enter text for {key}.")
    value = value.strip()
    require((value or optional) and len(value) <= limit and not re.search(r"[\x00-\x08\x0b-\x1f]", value),
            f"Check {key}. Enter {'up to' if optional else '1 to'} {limit} characters.")
    return value


def choice(value, options, label="option"):
    require(isinstance(value, str) and value in options, f"Select a valid {label}.")
    return value


def number(value, maximum=2**53-1):
    require(type(value) in (int, str) and re.fullmatch(r"[1-9][0-9]{0,15}", str(value)) and int(value) <= maximum,
            f"Enter a whole number from 1 to {maximum}.")
    return int(value)


def day(value):
    try:
        result = date.fromisoformat(value)
        if result.isoformat() == value and 1900 <= result.year <= 9998:
            return value
    except (ValueError, TypeError):
        pass
    raise Problem("Enter a valid date in YYYY-MM-DD format.")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def money(value, *, zero=False, signed=False):
    require(isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,10}(?:\.[0-9]{1,2})?", value),
            "Use a plain decimal amount with up to two places, such as 125.40.")
    result = int(Decimal(value) * 100)
    require((zero or result) and (signed or result >= 0) and abs(result) <= MAX,
            "Check the amount. Use a positive value unless a signed amount is requested.")
    return result


def rounded(value):
    return int(Decimal(value).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def decimal_text(cents):
    return ("-" if cents < 0 else "") + f"{abs(cents)//100}.{abs(cents)%100:02}"


def pack(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(value).hexdigest()


def db_open(path):
    db = sqlite3.connect(str(path), timeout=8, isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.execute("PRAGMA recursive_triggers=ON")
    db.execute("PRAGMA synchronous=FULL")
    return db


def init(path):
    db = db_open(path)
    try:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1, 2, 3, 4):
            raise Problem("Unknown database version. Use the matching Alder release.")
        if version == 4:
            require(db.execute("SELECT minimum FROM reader_floor WHERE id=1").fetchone()[0]=="0.5.0","Use a matching or newer Alder reader.")
            return
        if version:
            from run import copy_checked
            import secrets
            old = Path(path)
            backup = old.with_name("Before-Alder-050-"+secrets.token_hex(5)+".sqlite3")
            copy_checked(old, backup, legacy=True)
        else:
            require(not db.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone(),
                    "This is not an empty or recognized Alder ledger. Restore a verified copy.")
        # Upgrade all pending versions together. A failure leaves the previous format intact.
        scripts = []
        for num in range(version+1, 5):
            sql = Path(__file__).with_name("migrations").joinpath(f"{num:03}.sql").read_text(encoding="utf8")
            first = sql.index("BEGIN IMMEDIATE;") + len("BEGIN IMMEDIATE;")
            scripts.append(sql[first:sql.rindex("COMMIT;")])
        db.executescript("BEGIN IMMEDIATE;\n" + "\n".join(scripts))
        from run import verify
        verify(db)
        db.commit()
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()


@contextmanager
def transaction(db, write=True):
    db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
    try:
        yield
        db.commit()
    except BaseException:
        db.rollback()
        raise


def rows(db, sql, *params):
    return [dict(row) for row in db.execute(sql, params)]


def find(db, sql, *params):
    row = db.execute(sql, params).fetchone()
    require(row is not None, "This record is unavailable in the selected business.", 404)
    return dict(row)


def chart(country):
    bank = "Chequing" if country == "CA" else "Checking"
    tax = "GST/HST & provincial tax" if country == "CA" else "Sales & use tax"
    return [
        ("1000", bank, "Asset", "bank"), ("1010", "Cash on hand", "Asset", "bank"),
        ("1100", "Accounts receivable", "Asset", "ar"), ("1150", "Due from related companies", "Asset", "group"), ("1160","Supplier credits receivable","Asset","suppliercredit"), ("1200", "Inventory", "Asset", "stock"),
        ("1300", "Input tax recoverable" if country == "CA" else "Other receivables", "Asset", "input" if country=="CA" else ""),
        ("1400", "Prepaid expenses", "Asset", ""), ("1500", "Equipment", "Asset", "asset"),
        ("1590", "Accumulated depreciation", "Asset", "asset"),
        ("2000", "Accounts payable", "Liability", "ap"), ("2050", "Due to related companies", "Liability", "group"), ("2100", tax+" payable", "Liability", "tax"),
        ("2150", "Credit card", "Liability", "card"), ("2200", "Payroll liabilities", "Liability", "payroll"),
        ("2300", "Loans payable", "Liability", "loan"), ("2400", "Accrued expenses", "Liability", ""),
        ("3000", "Contributed capital", "Equity", ""), ("3100", "Retained earnings", "Equity", ""),
        ("3200", "Drawings", "Equity", ""), ("4000", "Sales", "Revenue", ""),
        ("4100", "Service revenue", "Revenue", ""), ("4900", "Realised exchange gain or loss", "Revenue", "fx"),
        ("5000", "Cost of goods sold", "Expense", ""), ("5100", "Office supplies", "Expense", ""),
        ("5200", "Rent", "Expense", ""), ("5300", "Professional fees", "Expense", ""),
        ("5400", "Travel", "Expense", ""), ("5500", "Wages", "Expense", ""),
        ("5510", "Employer contributions", "Expense", ""), ("5600", "Depreciation", "Expense", ""),
        ("5700", "Interest", "Expense", ""), ("5800", "Bank fees", "Expense", ""),
        ("5900", "Utilities", "Expense", ""), ("5950", "Bad debts", "Expense", "")]


def new_book(db, user, p, practice=False):
    country = choice(p.get("country"), REGIONS, "country")
    region = choice(p.get("region"), REGIONS[country], "province, territory or state")
    currency = choice(p.get("currency"), CURRENCIES, "functional currency")
    config = {k: field(p, k, 250, True) for k in ("locality", "registrations", "payroll", "timezone", "tax_area", "classification")}
    config.update(framework=choice(p.get("framework"), FRAMEWORKS[country], "framework"),
                  fiscal=number(p.get("fiscal"), 12), structure=field(p, "structure", 70), method="Accrual")
    name = field(p, "name", 90)
    book = db.execute("INSERT INTO books(name,practice,country,region,currency,config) VALUES(?,?,?,?,?,?)",
                      (name, int(practice), country, region, currency, pack(config))).lastrowid
    db.execute("INSERT INTO members VALUES(?,?,'Owner')", (book, user))
    db.executemany("INSERT INTO accounts VALUES(?,?,?,?,?)", [(book, *a) for a in chart(country)])
    ctx = Book(db, user, book)
    ctx.audit("Practice created" if practice else "Company created", name)
    return ctx


class Book:
    def __init__(self, db, user, book):
        self.db, self.user, self.id = db, user, number(book)
        self.info = find(db, """SELECT b.*,m.role FROM books b JOIN members m ON b.id=m.book
                            WHERE m.actor=? AND b.id=? AND b.archived=0""", user, self.id)
        self.info["config"] = json.loads(self.info["config"])
        self.accounts = {a["code"]: a for a in rows(db, "SELECT * FROM accounts WHERE book=? ORDER BY code", self.id)}

    def allow(self, *roles):
        require(self.info["role"] in roles, "Your role does not allow this action.", 403)

    def write(self):
        self.allow("Owner", "Reviewer", "Bookkeeper")

    def audit(self, action, detail):
        self.db.execute("INSERT INTO audit(book,actor,stamp,action,detail) VALUES(?,?,?,?,?)",
                        (self.id, self.user, now(), action, str(detail)))

    def event(self, kind, when, data, ref=None, journal=None, parent=None):
        self.write()
        event = self.db.execute("""INSERT INTO events(book,kind,day,ref,journal,parent,data,actor,stamp)
                                VALUES(?,?,?,?,?,?,?,?,?)""",
                                (self.id, kind, day(when), ref, journal, parent, pack(data), self.user, now())).lastrowid
        display=data.get("supplierRef",ref) if kind in ("Bill","Expense") else ref
        self.audit(kind, f"#{event} {display or ''}" + (f" · J{journal}" if journal else ""))
        return event

    def events(self, kind=None, parent=None):
        sql = "SELECT * FROM events WHERE book=?"
        args = [self.id]
        for col, value in (("kind", kind), ("parent", parent)):
            if value is not None:
                sql += f" AND {col}=?"
                args.append(value)
        return [unpack(row) for row in rows(self.db, sql+" ORDER BY day,id", *args)]

    def get(self, ident, *kinds):
        row = find(self.db, "SELECT * FROM events WHERE book=? AND id=?", self.id, number(ident))
        require(row["kind"] in kinds, "Choose a matching source record.")
        return unpack(row)

    def account(self, code, kinds=None, controls=None):
        choice(code, self.accounts, "account")
        item = self.accounts[code]
        require((not kinds or item["kind"] in kinds) and (not controls or item["control"] in controls),
                "This account is reserved for a different transaction type.")
        return code

    def post(self, when, memo, kind, lines, tag="", reversal=None):
        self.write()
        require(self.db.in_transaction, "A write transaction is required.")
        require(day(when) > self.info["locked"], "This period is locked. Choose an open posting date.")
        # A generated close has at most one line per account, including retained earnings.
        maximum=len(self.accounts) if kind in ("Closing","Transfer opening") else 121 if kind=="Payroll" else 100
        require(len(lines)<=maximum, f"This journal exceeds the limit of {maximum} lines.")
        require(2<=len(lines) and len({x[0] for x in lines})>1,"Use at least two different accounts.")
        require(sum(x[1] for x in lines) == 0, "Debits must equal credits. Correct the difference before posting.")
        for code, amount, *_ in lines:
            self.account(code)
            require(type(amount) is int and 0 < abs(amount) <= MAX, "Check the amount on each line.")
        # Bound aggregate turnover below the safe integer transport range.
        total = self.db.execute("SELECT coalesce(sum(amount),0) FROM lines WHERE book=? AND amount>0", (self.id,)).fetchone()[0]
        require(total+sum(max(0,x[1]) for x in lines) < 4_000_000_000_000_000, "Local ledger capacity reached.")
        jid = self.db.execute("""INSERT INTO journals(book,day,memo,kind,actor,stamp,reversal)
                              VALUES(?,?,?,?,?,?,?)""", (self.id, when, memo, kind, self.user, now(), reversal)).lastrowid
        self.db.executemany("INSERT INTO lines(book,journal,code,amount,tag) VALUES(?,?,?,?,?)",
                            [(self.id, jid, x[0], x[1], x[2] if len(x)>2 else tag) for x in lines])
        self.db.execute("UPDATE journals SET sealed=1 WHERE id=?", (jid,))
        self.audit("Post "+kind, f"J{jid} · {when} · {memo}")
        return jid

    def manual(self, p):
        kind = choice(p.get("kind"), ["Journal", "Opening", "Adjustment", "Accrual", "Prepayment"])
        items = p.get("lines")
        require(isinstance(items, list) and 2 <= len(items) <= 100, "Enter two to 100 journal lines.")
        lines = []
        for item in items:
            require(isinstance(item, dict), "Check the journal lines.")
            code = self.account(item.get("code"), controls=["", "bank", "card"])
            dr, cr = [money(item.get(side) or "0", zero=True) for side in ("debit", "credit")]
            require(bool(dr) != bool(cr), "Enter either a debit or a credit on each line.")
            lines.append((code, dr-cr, field(item, "tag", 60, True) or field(p, "tag", 60, True)))
        return self.post(p.get("day"), field(p,"memo"), kind, lines)

    def reverse(self, p):
        j = find(self.db, "SELECT * FROM journals WHERE book=? AND id=? AND sealed=1", self.id, number(p.get("id")))
        require(j["kind"] in ("Journal","Opening","Adjustment","Accrual","Prepayment","Expense"),
                "Use the linked subledger to correct this transaction. A standalone reversal would break its balance.")
        require(day(p.get("day")) >= j["day"], "The reversal cannot precede the original.")
        lines = rows(self.db,"SELECT * FROM lines WHERE book=? AND journal=?", self.id,j["id"])
        return self.post(p["day"], f"Reverse J{j['id']} · "+field(p,"memo"), "Reversal",
                         [(x["code"],-x["amount"],x["tag"]) for x in lines], reversal=j["id"])


def unpack(row):
    item={**row,"data":json.loads(row["data"])}
    if item["kind"] in ("Bill","Expense") and "supplierRef" in item["data"]:
        item["ref"]=item["data"]["supplierRef"]
    return item
