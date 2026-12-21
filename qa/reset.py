"""Reset each practice business and prove that the original stays archived and unchanged."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"App"))
from tests.test_kernel import Case
from alder.core import Book, db_open, Problem
from alder.service import trial
from alder.practice import SCENARIOS
from alder.practice_pay import current
from contextlib import closing
from run import verify


def run(case):
    originals=[]
    for name in SCENARIOS:
        before=case.do("practice",scenario=name)["book"]
        old=Book(case.db,1,before)
        count=len(old.events())
        case.do("answer",book=before,id=1,answer=2)
        updated=case.do("reset",book=before,confirm="RESET")["book"]
        assert updated!=before
        case.assertRaises(Problem,Book,case.db,1,before)
        with closing(db_open(case.path)) as db:
            c=Book(db,1,updated)
            assert len(c.events("Employee"))==5 and len(c.events("Payroll"))==12
            assert len(c.events("Pay detail"))==52
            assert len(current(c,c.events())["details"])==5
            assert sum(trial(c).values())==0
            assert not c.events("Attempt")
            assert db.execute("SELECT count(*) FROM events WHERE book=?",(before,)).fetchone()[0]==count+1
        originals.append(before)
        print("PASS archived, reset and reopened",name)
    assert len(originals)==15
    verify(case.db)


if __name__=="__main__":
    fixture=Case()
    fixture.setUp()
    try:run(fixture)
    finally:fixture.doCleanups()
