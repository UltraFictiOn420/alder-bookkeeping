"""0.3.3 release controls. All cases use temporary training books."""
import json
from datetime import date,timedelta
from contextlib import closing
from .test_kernel import Case, BASE
from .test_staff import PERSON, PERIOD, DATES
from alder import alberta
from alder.core import Book, Problem, db_open, decimal_text, transaction
from alder.closing import readiness
from alder.service import ledger, trial
from alder.workflow import snapshot

MAR="2025-03-31"
APR="2025-04-30"
YEAR="2025-12-31"


class Safeguards(Case):
    def shift(self,vacation=False):
        emp=self.do("employee",**dict(PERSON,openingVacation="0",vacationCredit="0"))["event"]
        t=self.do("hours",id=emp,day="2025-03-05",**({"vacation":"8"} if vacation else {"regular":"8"}))["event"]
        self.do("timeDecision",id=t,decision="Approved")
        return emp,t

    def post(self,amt="100",when=MAR):
        return self.do("journal",kind="Journal",day=when,memo="Counter sale",
            lines=[dict(code="1000",debit=amt),dict(code="4100",credit=amt)])["journal"]

    def review(self,cutoff,mode):
        r=readiness(self.c,cutoff,mode)
        return dict(day=cutoff,confirm="LOCK" if mode=="lock" else "CLOSE",reviewKey=r["reviewKey"],lastJournal=r["lastJournal"])

    def test_signoff_blocks_changed_journals_and_allows_april(self):
        self.post()
        p=self.review(MAR,"lock")
        self.post("999")
        self.assertRaisesRegex(Problem,"999.00",self.do,"lock",**p)
        self.assertFalse(self.c.info["locked"])
        self.assertEqual(self.c.events("Closing review"),[])
        p=self.review(MAR,"lock")
        self.post("1",APR)
        self.do("lock",**p)
        self.assertEqual(self.c.events("Closing review")[0]["data"]["journals"],2)

    def test_changed_decision_without_new_journal(self):
        self.post()
        _,t=self.shift()
        signed=self.review(YEAR,"yearclose")
        self.do("correctTime",id=t,regular="6",day=MAR,reason="Timesheet",confirmed="yes")
        self.assertRaisesRegex(Problem,"changed",self.do,"yearclose",**signed)
        self.assertFalse(self.c.events("Year close"))
        self.do("yearclose",**self.review(YEAR,"yearclose"))
        self.assertEqual(self.c.info["locked"],YEAR)

    def test_month_end_rounding_and_fiscal_sequence(self):
        self.post("100","2024-03-01")
        self.post("250")
        self.assertRaises(Problem,self.do,"yearclose",day=YEAR,confirm="CLOSE")
        for end,n in [("2024-12-31",-10000),(YEAR,-35000)]:
            self.do("yearclose",**self.review(end,"yearclose"))
            self.assertEqual(trial(self.c,end)["3100"],n)

    def test_catchup_keeps_schedule(self):
        a=self.do("asset",bank="1000",day="2025-02-20",ref="A",name="Equipment",amount="1200.01",months="12")["event"]
        self.do("depreciate",day="2025-02-28",id=a,name="Monthly",ref="D")
        self.assertRaisesRegex(Problem,"depreciation",self.do,"lock",day=MAR,confirm="LOCK")
        with transaction(self.db): self.db.execute("UPDATE books SET locked=? WHERE id=?",(MAR,self.book))
        old=ledger(self.c,MAR)
        p=dict(id=a,index=2,day=APR,through=APR,reason="Verified schedule",confirmed="yes")
        self.do("scheduleCharges",**p)
        self.assertRaises(Problem,self.do,"scheduleCharges",**p)
        self.assertEqual(ledger(self.c,MAR),old)
        self.assertEqual(trial(self.c,APR)["1590"],-30000)
        self.do("scheduleCharges",**dict(p,index=4,day="2026-01-31",through="2026-01-31"))
        self.assertEqual(trial(self.c)["1590"],-120001)

    def test_leave_recovery_and_replacement(self):
        emp,t=self.shift(True)
        self.assertRaises(Problem,self.do,"lock",day=MAR,confirm="LOCK")
        self.assertRaises(Problem,self.do,"yearclose",day=YEAR,confirm="CLOSE")
        with transaction(self.db): self.db.execute("UPDATE books SET locked=? WHERE id=?",(MAR,self.book))
        correction=dict(id=t,regular="6",confirmed="yes",day="2025-04-01",reason="Shift card")
        self.do("member",name="reader",role="Bookkeeper")
        self.assertRaises(Problem,self.do,"correctTime",uid=2,**correction)
        self.do("correctTime",**correction)
        self.assertRaises(Problem,self.do,"correctTime",**dict(correction,regular="5"))
        pay=dict(PERIOD,staff=[dict(id=emp,version=emp)],day="2025-04-02")
        original=self.do("payRun",**pay)["event"]
        self.assertEqual(trial(self.c)["5500"],12000)
        self.assertEqual(self.c.get(t,"Time record")["data"]["vacation"],800)
        self.assertRaises(Problem,self.do,"correctTime",**dict(correction,regular="4"))
        self.do("cancelRun",id=original,day="2025-05-02",ref="VOID",reason="Correction")
        self.assertRaisesRegex(Problem,"overlap",self.do,"payRun",**dict(pay,ref="NEW"))
        self.do("payRun",**dict(pay,ref="NEW",day="2025-05-03"))
        self.assertEqual([trial(self.c,d)["5500"] for d in (MAR,APR,"2025-05-02",YEAR)],[0,12000,0,12000])
        self.assertEqual(self.c.events("Pay detail")[-1]["data"]["replaces"][0]["reversedOn"],"2025-05-02")

    def test_hire_and_final_settlement(self):
        i=self.do("employee",**dict(PERSON,hire="2025-03-10",end="2025-04-01"))["event"]
        self.assertEqual(snapshot(self.c,dict(DATES,end="2025-02-28"))["reports"]["Leave balances"]["rows"],[])
        p=dict(id=i,bank="vacation",hours="3",note="Verified final record",day=APR)
        self.assertRaises(Problem,self.do,"leave",**p)
        self.assertRaises(Problem,self.do,"leave",**dict(p,day="2025-03-09",final="yes"))
        self.do("leave",**dict(p,final="yes"))
        self.assertTrue(self.c.events("Leave change")[0]["data"]["final"])

    def test_repeated_purchase_confirmation(self):
        v=self.do("contact",kind="Supplier",name="Supplier")["event"]
        data=dict(day=MAR,due=APR,amount="125",code="5100",ref="P-45",contact=v,tax="Outside scope",evidence="Test",memo="Supplies")
        bill=self.do("issue",kind="Bill",**data)["event"]
        self.do("settle",day=MAR,amount="125",id=bill,bank="1000",ref="A")
        self.assertRaises(Problem,self.do,"issue",kind="Expense",bank="1000",**data)
        self.assertEqual(trial(self.c)["1000"],-12500)
        self.do("issue",kind="Expense",bank="1000",**dict(data,distinct="yes",distinctFrom=bill,distinctReason="Two purchase slips verified"))
        self.assertEqual(self.c.events("Expense")[0]["data"]["distinctPurchase"]["source"],bill)

    def test_fee_once_and_rollback(self):
        for value in ("40","60"): self.post(value)
        self.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-31,Processor,97,D01")
        row=self.c.events("Bank row")[0]["id"]
        pairs=[dict(row=row,line=x["id"]) for x in ledger(self.c) if x["code"]=="1000"]
        pairs[0]["fee"]="3"
        opts=dict(pairs=pairs,bank="1000",day=MAR,ending="97")
        self.assertRaises(Problem,self.do,"reconcile",**dict(opts,ending="96"))
        self.assertEqual(trial(self.c)["5800"],0)
        self.do("reconcile",**opts)
        self.assertRaises(Problem,self.do,"reconcile",**opts)
        self.assertEqual(trial(self.c)["5800"],300)
        self.assertEqual(trial(self.c)["1000"],9700)
        self.assertEqual(len(snapshot(self.c,DATES)["matches"]),3)

    def test_import_receipt_references(self):
        from alder.banking import preview
        data="date,description,amount,reference\n2025-03-31,Coffee,-4,POS"
        contents=dict(bank="1000",csv=data+"\n2025-03-31,Coffee,-4,POS")
        self.assertRaises(Problem,self.do,"import",**contents)
        x=self.do("import",**contents,decisions={preview(self.c,contents)[1]["review"]:"skip"})
        self.assertEqual((x["sourceRows"],x["added"],x["excluded"],x["skipped"]),(2,1,1,1))
        opts=dict(bank="1000",csv=data+"-2")
        self.assertRaises(Problem,self.do,"import",**opts)
        r=preview(self.c,opts)[0]
        self.do("import",decisions={r["review"]:"keep"},**opts)
        self.assertEqual(len(self.c.events("Bank row")),2)

    def test_journal_draft_ownership_and_atomic_completion(self):
        self.do("member",name="reader",role="Bookkeeper")
        fields=dict(kind="Journal",tag="My site",memo="Standalone",day=MAR)
        item=self.do("saveWork",kind="Journal",fields=fields,items=[dict(code="1000",debit="12.")])
        self.assertFalse(snapshot(Book(self.db,2,self.book),DATES)["unfinished"])
        opts=dict(fields,**item,lines=[dict(code="1000",debit="12"),dict(code="4100",credit="11")])
        self.assertRaises(Problem,self.do,"journal",**opts)
        self.assertEqual(len(snapshot(self.c,DATES)["unfinished"]),1)
        opts["lines"][1]["credit"]="12"
        self.do("journal",**opts)
        self.assertRaises(Problem,self.do,"journal",**opts)
        self.assertFalse(snapshot(self.c,DATES)["unfinished"])

    def test_cheque_number_permission_and_evidence(self):
        from .test_staff import PERSON
        ids=[]
        for code in ["ONE","TWO"]:
            i=self.do("employee",**dict(PERSON,method="Cheque",basis="Salary",rate="26000",code=code))["event"]
            ids.append(dict(id=i,version=i))
        self.do("payRun",staff=ids,**PERIOD)
        details=self.c.events("Pay detail")
        self.do("issueCheques",bank="1000",ids=[x["id"] for x in details],serial=600,verified="yes")
        self.do("member",name="reader",role="Bookkeeper")
        view=snapshot(Book(self.db,2,self.book),DATES)
        self.assertEqual([x["serial"] for x in view["instruments"]],[600,601])
        self.assertFalse(view["staff"])
        self.assertNotIn("Ada North",json.dumps(view))
        self.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-21,Cheque 601,-1000,601")
        row=self.c.events("Bank row")[0]["id"]
        pairs=[dict(row=row,line=details[0]["data"]["bankLine"])]
        params=dict(bank="1000",day=MAR,ending="-1000",pairs=pairs)
        self.assertRaises(Problem,self.do,"reconcile",uid=2,**params)
        self.assertRaises(Problem,self.do,"reconcile",**params)
        pairs[0]["line"]=details[1]["data"]["bankLine"]
        self.do("reconcile",uid=2,**params)
        self.assertEqual([x["cleared"] for x in snapshot(self.c,DATES)["cheques"]["register"]],[False,True])

    def test_every_alberta_company_end_to_end(self):
        names=set()
        for sector in alberta.FIRMS:
            with self.subTest(sector=sector):
                b=self.do("practice",scenario=sector)["book"]
                c=Book(self.db,1,b)
                ex=alberta.progress(c,c.events())
                self.assertFalse(ex["passed"])
                self.assertEqual(len(c.events("Pay detail")),52)
                self.assertEqual(len(c.events("Payroll")),12)
                self.assertEqual(len(c.events("Reconciliation")),5)
                self.assertGreater(ex["shifts"],150)
                self.assertEqual(len(c.events("Employee")),5)
                names.update(e["data"]["first"]+" "+e["data"]["last"] for e in c.events("Employee"))
                assert all(e["data"]["city"]==ex["city"] and e["data"]["notes"] for e in c.events("Employee"))
                _,expected=alberta.challenge(c.events(),ex)
                self.assertFalse(self.do("fieldExercise",book=b,result="0")["correct"])
                self.assertTrue(self.do("fieldExercise",book=b,result=decimal_text(expected))["correct"])
                end=ex["end"]
                self.do("reverse",book=b,id=ex["duplicate"],day=end,memo="Duplicate copy")
                self.do("settle",book=b,id=ex["invoice"],bank="1000",ref="TRANSFER",amount=decimal_text(ex["receipt"]),day=end)
                fee=decimal_text(ex["fee"])
                self.do("journal",book=b,kind="Journal",day=end,memo="Fee",lines=[dict(code="5800",debit=fee),dict(code="1000",credit=fee)])
                state=snapshot(c,dict(start=ex["through"],end=end))
                self.assertTrue(state["exercise"]["checks"][-1])
                self.assertFalse(state["exercise"]["passed"])
                pairs=[]
                for row in state["bankOpen"]:
                    candidates=[x for x in state["lines"] if x["code"]=="1000" and x["day"]==row["day"] and x["amount"]==row["amount"]]
                    self.assertEqual(len(candidates),1)
                    pairs.append(dict(row=row["id"],line=candidates[0]["id"]))
                self.do("reconcile",book=b,bank="1000",day=end,pairs=pairs,ending=decimal_text(ex["target"]))
                with closing(db_open(self.path)) as reopened:
                    after=snapshot(Book(reopened,1,b),dict(start=ex["through"],end=end))
                    self.assertTrue(after["exercise"]["passed"])
                    self.assertTrue(after["exercise"]["challenge"]["solved"])
                    self.assertEqual(after["stats"]["arDifference"],0)
                    self.assertEqual(after["stats"]["apDifference"],0)
                    self.assertEqual(after["stats"]["assets"],after["stats"]["liabilities"]+after["stats"]["equity"])
                if sector=="Heating & plumbing":
                    new=self.do("reset",book=b,confirm="RESET")["book"]
                    book=Book(self.db,1,new)
                    self.assertFalse(alberta.progress(book,book.events())["passed"])
                    self.assertRaises(Problem,Book,self.db,1,b)
        self.assertEqual(len(names),30)
        self.assertEqual(ledger(self.c),[])

    def test_leap_year_and_first_day_in_january(self):
        for today in (date(2024,3,1),date(2027,1,1)):
            with transaction(self.db):
                b=alberta.begin(self.db,1,"Mountain hospitality",today)["book"]
            c=Book(self.db,1,b)
            self.assertEqual(c.events("Month exercise")[0]["day"],(today-timedelta(days=1)).isoformat())
            self.assertEqual(len(c.events("Payroll")),12)

    def test_same_count_divergent_history(self):
        from alder.copies import record
        from alder.service import command
        from run import copy_checked
        from secrets import token_hex
        self.post()
        branch=self.path.parent/"branch.db"
        copy_checked(self.path,branch)
        self.post("10")
        here=record(self.c)
        with closing(db_open(branch)) as other:
            command(other,1,dict(action="journal",book=self.book,request=token_hex(12),day=MAR,kind="Journal",memo="Counter sale",
                lines=[dict(code="1000",debit="40"),dict(code="4100",credit="40")]))
            there=record(Book(other,1,self.book))
            self.assertEqual(here["file"],there["file"])
            self.assertEqual(len(here["entries"]),len(there["entries"]))
            self.assertEqual(here["entries"]["J1"],there["entries"]["J1"])
            self.assertNotEqual(here["entries"]["J2"],there["entries"]["J2"])
            self.assertEqual(trial(self.c)["1000"],11000)
            self.assertEqual(trial(Book(other,1,self.book))["1000"],14000)
        self.do("member",name="reader",role="Bookkeeper")
        self.assertRaises(Problem,record,Book(self.db,2,self.book))

    def test_bridge_late_posting(self):
        self.post()
        self.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-31,Sale,100,S1")
        self.do("reconcile",bank="1000",day=MAR,ending="100",pairs=[dict(line=ledger(self.c)[0]["id"],row=self.c.events("Bank row")[0]["id"])])
        self.post("90")
        r=snapshot(self.c,dict(DATES,end=MAR))["reports"]
        self.assertEqual(r["Bank to books"]["rows"][0],["1000",MAR,10000,9000,19000,0])
        self.assertEqual(r["Outstanding bank items"]["rows"][0][-1],"Added after reconciliation")

    def test_locked_budget_preserves_baseline(self):
        self.post("90")
        params=dict(name="Base",code="4100",day="2025-03-01",amount="100",ref="BV1")
        self.do("budget",**params)
        self.do("lock",**self.review(MAR,"lock"))
        self.assertRaises(Problem,self.do,"budget",**dict(params,amount="9000",ref="BV2"))
        self.assertEqual(snapshot(self.c,DATES)["reports"]["Budget vs actual"]["rows"][0][-1],-1000)

    def test_void_override_only_with_evidence(self):
        v=self.do("contact",kind="Supplier",name="Store")["event"]
        src=self.do("issue",kind="Expense",contact=v,bank="1000",ref="CHEQUE",memo="Supplies",amount="100",
                tax="Outside scope",evidence="Test",code="5100",day=MAR)["event"]
        for serial in ("600","601"):
            stock=self.do("issueCheques",bank="1000",serial=serial,verified="yes",ids=[src])["ids"]
            for state in ("Print requested","Printed"):
                self.do("chequeState",ids=stock,status=state,verified="yes")
            if serial=="600": self.do("chequeState",ids=stock,status="Void",reason="Damaged",verified="yes")
        self.do("import",bank="1000",csv="date,description,amount,reference\n2025-03-31,Chq #600,-100,600")
        pair=dict(line=next(x["id"] for x in ledger(self.c) if x["code"]=="1000"),row=self.c.events("Bank row")[0]["id"])
        args=dict(bank="1000",day=MAR,ending="-100",pairs=[pair])
        self.assertRaises(Problem,self.do,"reconcile",**args)
        pair.update(verified="yes",serial="601")
        self.assertRaises(Problem,self.do,"reconcile",**args)
        pair["reason"]="Verified bank correction and cleared image for 601."
        self.do("reconcile",**args)
        self.assertEqual(self.c.events("Reconciliation")[0]["data"]["decisions"][0]["selected"],601)
        self.assertEqual(trial(self.c)["1000"],-10000)
