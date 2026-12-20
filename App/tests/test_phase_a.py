"""Phase A acceptance. Work on disposable books and re-open after each financial result."""
import base64
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from .test_kernel import Case, BASE
from .test_staff import PERSON, PERIOD, DATES
from alder.closing import readiness
from alder.core import Book, Problem, db_open, init
from alder.purchases import review
from alder.service import command, ledger, trial
from alder.workflow import download, snapshot
from run import verify

MARCH="2025-03-31"
APRIL="2025-04-30"
YEAR="2025-12-31"
BYTES=base64.b64encode(b"%PDF-1.4\n% fictional purchase evidence\n%%EOF\n").decode()


class PhaseA(Case):
    def reopen(self):
        self.db.close()
        init(self.path)
        self.db=db_open(self.path)
        self.addCleanup(self.db.close)
        verify(self.db)
        self.assertEqual(sum(trial(self.c).values()),0)

    def paid_bill(self):
        supplier=self.do("contact",kind="Supplier",name="Pine Parts")["event"]
        invoice=dict(contact=supplier,ref="VEN-90",code="5100",day=MARCH,due=MARCH,amount="100",
                     memo="Parts",tax="Outside scope",evidence="Training")
        bill=self.do("issue",kind="Bill",**invoice)["event"]
        self.do("settle",day=MARCH,id=bill,ref="PAY-90",amount="100",bank="1000")
        return bill,dict(invoice,kind="Expense",bank="1000")

    def saved(self,**expense):
        kind=expense.pop("kind")
        return self.do("saveWork",kind=kind,items=[],fields={k:str(v) for k,v in expense.items()})

    def signed(self,mode="lock",end=MARCH):
        r=readiness(self.c,end,mode)
        return dict(day=end,confirm="LOCK" if mode=="lock" else "CLOSE",
                    reviewKey=r["reviewKey"],lastJournal=r["lastJournal"])

    def test_A01_missing_month_then_repair_after_legacy_lock(self):
        machine=self.do("asset",day="2025-02-06",name="Mill",ref="MILL",amount="1200",
                        months="12",bank="1000")["event"]
        self.do("depreciate",day="2025-02-28",id=machine,ref="FEB",name="February")
        for mode,end in (("lock",MARCH),("yearclose",YEAR)):
            r=readiness(self.c,end,mode)
            self.assertEqual((r["charges"][0]["due"],r["charges"][0]["amount"]),(MARCH,10000))
            self.assertRaisesRegex(Problem,"depreciation",self.do,mode,**self.signed(mode,end))
        # Recreate a previously allowed lock to exercise in-place recovery.
        self.db.execute("UPDATE books SET locked=? WHERE id=?",(MARCH,self.book))
        old=ledger(self.c,MARCH)
        self.assertEqual(trial(self.c,MARCH)["1590"],-10000)
        fields=dict(id=machine,day="2025-04-01",through=MARCH,index=2,reason="Missed month",confirmed="yes")
        self.assertRaises(Problem,self.do,"scheduleCharges",**dict(fields,day="2025-05-01"))
        self.do("scheduleCharges",**fields)
        self.do("scheduleCharges",**dict(fields,day=APRIL,through=APRIL,index=3))
        self.reopen()
        self.assertEqual(ledger(self.c,MARCH),old)
        balances=trial(self.c,APRIL)
        self.assertEqual(balances["1500"]+balances["1590"],90000)
        self.assertEqual(self.c.events("Depreciation",machine)[1]["data"]["due"],MARCH)
        self.assertFalse(readiness(self.c,APRIL,"lock")["charges"])

    def test_A02_correct_approved_leave_preserve_both_approvals(self):
        person=self.do("employee",**dict(PERSON,vacationCredit="0",openingVacation="0"))["event"]
        t=self.do("hours",id=person,day="2025-03-03",vacation="8")["event"]
        approval=self.do("timeDecision",id=t,decision="Approved")["event"]
        self.assertRaisesRegex(Problem,"leave",self.do,"lock",**self.signed())
        self.db.execute("UPDATE books SET locked=? WHERE id=?",(MARCH,self.book))
        self.do("member",name="reader",role="Bookkeeper")
        correction=dict(id=t,day="2025-04-01",regular="6",reason="Rechecked work order",confirmed="yes")
        self.assertRaises(Problem,self.do,"correctTime",uid=2,**correction)
        self.do("correctTime",**correction)
        pay=dict(PERIOD,day="2025-04-02",staff=[dict(id=person,version=person)])
        self.do("payRun",**pay)
        self.reopen()
        self.assertEqual(self.c.get(approval,"Time decision")["data"]["decision"],"Approved")
        change=self.c.events("Time correction",t)[0]["data"]
        self.assertEqual((change["originalApproval"],change["decision"],change["before"]["vacation"],
                          change["after"]["regular"]),(approval,"Approved",800,600))
        self.assertEqual(self.c.events("Pay detail")[0]["data"]["gross"],12000)
        self.assertEqual((trial(self.c,MARCH)["5500"],trial(self.c,APRIL)["5500"]),(0,12000))
        self.assertRaises(Problem,self.do,"correctTime",**correction)

    def test_A03_two_users_invoice_refresh_and_april_independence(self):
        self.do("member",name="reader",role="Bookkeeper")
        customer=self.do("contact",kind="Customer",name="North Studio")["event"]
        checked=self.signed()
        with closing(db_open(self.path)) as other:
            p=dict(book=self.book,kind="Invoice",action="issue",amount="999",ref="I-999",
                   contact=customer,day=MARCH,due=APRIL,tax="Outside scope",memo="Late sale",
                   evidence="Fictional",code="4100",request="march-invoice-999")
            command(other,2,p)
            self.assertRaisesRegex(Problem,"999.00",self.do,"lock",**checked)
            self.assertFalse(self.c.info["locked"])
            current=self.signed()
            self.assertEqual(readiness(self.c,MARCH,"lock")["recent"][0]["amount"],99900)
            command(other,2,dict(p,day=APRIL,ref="APR",amount="7",request="april-invoice-7"))
            self.do("lock",**current)
        self.reopen()
        self.assertEqual(self.c.info["locked"],MARCH)
        self.assertEqual((trial(self.c,MARCH)["1100"],trial(self.c,APRIL)["1100"]),(99900,100600))
        self.assertEqual([x["data"]["revision"] for x in self.c.events("Closing review")],[current["reviewKey"]])

    def test_A03_require_review_and_recheck_hard_stops(self):
        for mode,confirm,end in (("lock","LOCK",MARCH),("yearclose","CLOSE",YEAR)):
            bare=dict(action=mode,day=end,book=self.book,confirm=confirm,request="without-key-"+mode)
            self.assertRaisesRegex(Problem,"Review the cutoff",command,self.db,1,bare)
        checked=self.signed()
        self.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-03,Unmatched,100,R1")
        self.assertRaisesRegex(Problem,"unmatched",self.do,"lock",**checked)
        self.reopen()
        self.assertFalse(self.c.info["locked"])
        self.assertFalse(self.c.events("Closing review"))


    def test_A04_replacement_only_clears_with_reviewed_evidence(self):
        self.paid_bill()
        payment=self.c.events("Payment")[0]["id"]
        def printed(n):
            ids=self.do("issueCheques",bank="1000",ids=[payment],serial=n,verified="yes")["ids"]
            for state in ("Print requested","Printed"):
                self.do("chequeState",ids=ids,status=state,verified="yes")
            return ids
        self.do("chequeState",ids=printed(600),status="Void",verified="yes",reason="Spoiled stock")
        new=printed(601)
        self.do("member",name="reader",role="Bookkeeper")
        self.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-31,Cheque 600,-100,600")
        row=self.c.events("Bank row")[0]["id"]
        line=next(x["id"] for x in ledger(self.c) if x["code"]=="1000")
        item=dict(row=row,line=line)
        data=dict(bank="1000",day=MARCH,ending="-100",pairs=[item])
        self.assertRaises(Problem,self.do,"reconcile",**data)
        item.update(verified="yes",serial=601,reason="Bank image shows replacement 601")
        self.assertRaises(Problem,self.do,"reconcile",uid=2,**data)
        self.assertFalse(snapshot(self.c,DATES)["matches"])
        self.do("member",name="reader",role="Reviewer")
        self.do("reconcile",uid=2,**data)
        self.reopen()
        shown=snapshot(self.c,DATES)["cheques"]["register"]
        self.assertEqual([(x["serial"],x["cleared"]) for x in shown],[(600,False),(601,True)])
        self.assertEqual(self.c.events("Cheque clearance")[0]["parent"],new[0])
        decision=self.c.events("Reconciliation")[0]["data"]["decisions"][0]
        self.assertEqual((decision["named"],decision["selected"],decision["reason"]),(600,601,item["reason"]))
        self.assertEqual([l["amount"] for l in ledger(self.c) if l["code"]=="1000"],[-10000])

    def test_A04_two_numbers_in_one_statement_row(self):
        from alder.cheques import statement_numbers
        row=dict(ref="1000/000600",data=dict(memo="CHQ No. 601",amount=-10000))
        self.assertEqual(statement_numbers(row,{600,601}),[601,600])
        row["data"]["memo"]="Check-#600"
        self.assertEqual(statement_numbers(row,{600,601}),[600])
        row["data"]["amount"]=10000
        self.assertEqual(statement_numbers(row,{600,601}),[])

    def test_A05_failed_format_upgrade_is_atomic(self):
        with TemporaryDirectory() as tmp:
            dbfile=Path(tmp)/"old.sqlite3"
            with closing(db_open(dbfile)) as db:
                db.executescript((Path(__file__).parents[1]/"alder/migrations/001.sql").read_text())
                db.execute("CREATE INDEX receipt_content ON events(book)")
            self.assertRaises(sqlite3.OperationalError,init,dbfile)
            with closing(db_open(dbfile)) as db:
                self.assertEqual(db.execute("pragma user_version").fetchone()[0],1)
                self.assertFalse(db.execute("SELECT name FROM sqlite_master WHERE name='origin'").fetchone())
                verify(db,legacy=True)
            self.assertEqual(len(list(Path(tmp).glob("Before-Alder-040-*.sqlite3"))),1)

    def test_A06_same_purchase_one_receipt_and_one_cost(self):
        bill,base=self.paid_bill()
        before=ledger(self.c)
        for name in ["VEN-90","ven 90","Ven–90","ＶＥＮ９０"]:
            data=dict(base,ref=name)
            self.assertRaises(Problem,self.do,"issue",**data)
            target=review(self.c,data)["matches"][0]
            self.assertEqual((target["id"],target["due"]),(bill,0))
        draft=self.saved(**dict(base,ref="ven 90"))
        other=self.saved(**dict(base,ref="other"))
        options=dict(id=bill,confirmed="yes",bytes=BYTES,name="parts.pdf",**draft)
        self.assertRaises(Problem,self.do,"purchaseReceipt",**dict(options,**other))
        self.assertRaises(Problem,self.do,"purchaseReceipt",**dict(options,bytes="bm90LWEgcGRm"))
        self.assertEqual(len(snapshot(self.c,DATES)["unfinished"]),2)
        item=self.do("purchaseReceipt",request="receipt-test-001",**options)
        self.assertEqual(self.do("purchaseReceipt",request="receipt-test-001",**options),item)
        self.assertRaises(Problem,self.do,"purchaseReceipt",id=bill,confirmed="yes",bytes=BYTES,name="again.pdf")
        self.reopen()
        self.assertEqual(ledger(self.c),before)
        self.assertEqual([trial(self.c)[code] for code in ("1000","5100","2000")],[-10000,10000,0])
        self.assertEqual(self.c.events("File",bill)[0]["journal"],self.c.get(bill,"Bill")["journal"])
        self.assertEqual(download(self.c,dict(id=item["event"]))["bytes"],BYTES)
        self.assertEqual([x["workId"] for x in snapshot(self.c,DATES)["unfinished"]],[other["workId"]])
        self.assertEqual(len(self.c.events("Expense")),0)
        self.assertTrue(any(x["action"]=="Receipt linked" for x in snapshot(self.c,DATES)["audit"]))

    def test_A06_second_purchase_needs_explicit_evidence(self):
        bill,expense=self.paid_bill()
        distinct=dict(expense,distinctFrom=bill,distinct="yes")
        self.assertRaises(Problem,self.do,"issue",**distinct)
        self.assertRaises(Problem,self.do,"issue",**dict(distinct,distinctFrom=bill+1,distinctReason="Mismatch"))
        reason="Two sealed cartons with separate slips"
        new=self.do("issue",**dict(distinct,distinctReason=reason))["event"]
        self.reopen()
        self.assertEqual(self.c.get(new,"Expense")["data"]["distinctPurchase"],dict(source=bill,reviewed=[bill],reason=reason))
        self.assertEqual(trial(self.c)["1000"],-20000)
        self.assertRaises(Problem,self.do,"issue",**dict(distinct,distinctReason=reason))

    def test_A06_no_cross_company_wrong_draft_or_stale_attachment(self):
        bill,base=self.paid_bill()
        saved=self.saved(**base)
        actual=self.do("saveWork",kind="Expense",items=[],fields={"contact":str(base["contact"]),"ref":"VEN-90","memo":"revised"},**saved)
        p=dict(id=bill,name="parts.pdf",bytes=BYTES,confirmed="yes",**saved)
        self.assertRaises(Problem,self.do,"purchaseReceipt",**p)
        self.do("member",name="reader",role="Bookkeeper")
        self.assertRaises(Problem,self.do,"purchaseReceipt",uid=2,**dict(p,**actual))
        other=self.do("create",**dict(BASE,name="Other client"))["book"]
        self.assertRaises(Problem,self.do,"purchaseReceipt",book=other,**dict(p,**actual))
        self.assertFalse(self.c.events("File"))
        self.assertEqual(snapshot(self.c,DATES)["unfinished"][0]["fields"]["memo"],"revised")
        other_vendor=self.do("contact",kind="Supplier",name="Other Parts")["event"]
        self.do("issue",**dict(base,contact=other_vendor))
        self.reopen()
        self.assertEqual(trial(self.c)["1000"],-20000)

