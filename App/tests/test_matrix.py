from pathlib import Path
import time
import json
from .test_kernel import Case,BASE,OPEN
from alder.core import REGIONS,Book,Problem,transaction
from alder.imports import batch
from alder.service import trial,ledger
from alder.reports import projections
from alder.trade import tax,approve,tax_rule

ROOT=Path(__file__).resolve().parents[1]


class Matrix(Case):
    def test_every_canadian_region_and_ns_boundary(self):
        pack=json.loads((ROOT/"alder/ca_reference.json").read_text())
        covered=set()
        with transaction(self.db):
            for r in pack["windows"]:
                for region in r["regions"]:
                    covered.add(region)
                    rule=tax_rule(self.c,dict(region=region,scope="Test",name=region+r["day"],version=pack["version"],
                        verified=pack["verified"],day=r["day"],end=r["end"],source=pack["source"],
                        components=[dict(type=r["type"],rate=r["rate"])]))
                    approve(self.c,dict(id=rule,confirm="APPROVE"))
                    p=dict(tax=str(rule),day=r["day"],evidence="fixture")
                    self.assertEqual(tax(self.c,p,10000,True)["tax"],100*int(r["rate"]))
                    if region=="NS":
                        prior=r["end"]=="2025-03-31"
                        self.assertEqual(tax(self.c,p,10000,True)["tax"],1500 if prior else 1400)
                        self.assertRaises(Problem,tax,self.c,{**p,"day":"2025-04-01" if prior else "2025-03-31"},10000,True)
        self.assertEqual(covered,set(REGIONS["CA"]))

    def test_us_synthetic_components_all_regions(self):
        for region in REGIONS["US"]:
            b=self.do("create",**{**BASE,"country":"US","region":region,"framework":"US GAAP","currency":"USD"})["book"]
            c=Book(self.db,1,b)
            with transaction(self.db):
                r=tax_rule(c,dict(region=region,scope="Synthetic",name="Test",version="test-1",day="2025-01-01",
                    verified="2025-01-01",source="https://example.org/synthetic",components=[
                    dict(type="State",rate="4"),dict(type="District",rate="1.25")]))
                approve(c,dict(id=r,confirm="APPROVE"))
                self.assertEqual(tax(c,dict(day="2025-01-01",tax=str(r),evidence="test"),10000,True)["tax"],525)

    def test_bulk(self):
        data=(ROOT/"examples/opening.csv").read_text()
        with transaction(self.db):
            self.assertEqual(batch(self.c,dict(csv=data),True)["added"],2)
        self.assertFalse(ledger(self.c))
        self.assertRaises(Problem,self.do,"journalImport",csv=data.replace("5800,10.50","5800,10.49"))
        self.assertFalse(ledger(self.c))
        self.assertEqual(self.do("journalImport",csv=data)["added"],2)
        self.assertEqual(self.do("journalImport",csv=data)["added"],0)
        self.check("1000",998950)
        self.assertRaises(Problem,self.do,"journalImport",csv=data.replace("Account fee","Other"))
        self.do("import",bank="1000",csv=(ROOT/"examples/statement.csv").read_text())
        lines=ledger(self.c)
        pairs=[dict(row=e["id"],line=next(l["id"] for l in lines if l["code"]=="1000" and
               l["amount"]==e["data"]["amount"])) for e in self.c.events("Bank row")]
        self.do("reconcile",day="2025-01-31",bank="1000",ending="9989.50",pairs=pairs)

    def test_10000_lines(self):
        c=self.c
        with transaction(self.db):
            for j in range(100):
                c.post("2025-01-01",str(j),"Journal",[("1000",25),("3000",-25)]*50)
        elapsed=[]
        for i in range(5):
            start=time.perf_counter_ns()
            balances=trial(c)
            elapsed.append((time.perf_counter_ns()-start)//1_000_000)
            self.assertEqual(balances["1000"],125000)
        print("10k lines, trial balance, single reader, milliseconds",elapsed)
        self.assertEqual(len(projections(c,"2025-01-01","2025-12-31")["reports"]["General ledger"]["rows"]),10000)

