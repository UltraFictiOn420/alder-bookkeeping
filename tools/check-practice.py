"""Exercise the five month-end checks with payroll posted, then validate every source PDF."""
from contextlib import closing
from datetime import date
from io import BytesIO
from pathlib import Path
import sys

from pypdf import PdfReader

app = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "App"
sys.path.insert(0, str(app.resolve()))
from tests.test_kernel import Case
from alder import alberta
from alder.core import Book, transaction, db_open, decimal_text
from alder.practice import SCENARIOS
from alder.service import trial
from alder.workflow import snapshot
from run import verify


def review(case, scenario):
    with transaction(case.db):
        book = alberta.begin(case.db, 1, scenario, date(2026, 12, 20))["book"]
    c = Book(case.db, 1, book)
    files = case.db.execute(
        "SELECT content FROM files JOIN events ON files.event=events.id WHERE book=?", (book,)
    ).fetchall()
    case.assertEqual(len(files), 23)
    for row in files:
        reader = PdfReader(BytesIO(row[0]), strict=True)
        case.assertEqual(len(reader.pages), 1)
        case.assertIn("PRACTICE ONLY", reader.pages[0].extract_text())

    def act(action, **params):
        return case.do(action, book=book, **params)

    prior = snapshot(c, dict(start="2026-06-01", end="2026-12-20"))
    period = prior["payday"]
    act("payRun", verified="yes", **{k: period[k] for k in ("staff", "start", "end", "day", "ref", "bank")})
    ex = prior["exercise"]
    end = ex["end"]
    _, answer = alberta.challenge(c.events(), ex)
    case.assertFalse(act("fieldExercise", result="0")["correct"])
    case.assertTrue(act("fieldExercise", result=decimal_text(answer))["correct"])
    case.assertFalse(alberta.progress(c, c.events())["passed"])
    act("reverse", id=ex["duplicate"], day=end, memo="Second copy of the same receipt")
    act("settle", id=ex["invoice"], bank="1000", ref="LATE", amount=decimal_text(ex["receipt"]), day=end)
    fee = decimal_text(ex["fee"])
    act("journal", kind="Journal", day=end, memo="Bank service charge",
        lines=[dict(code="5800", debit=fee), dict(code="1000", credit=fee)])
    window = dict(start=ex["through"], end=end)
    state = snapshot(c, window)
    pairs = []
    for row in state["bankOpen"]:
        matches = [r for r in state["lines"] if r["code"] == "1000" and r["day"] == row["day"]
                   and r["amount"] == row["amount"]]
        case.assertEqual(len(matches), 1)
        pairs.append(dict(row=row["id"], line=matches[0]["id"]))
    case.assertTrue(pairs)
    act("reconcile", bank="1000", day=end, pairs=pairs, ending=decimal_text(ex["target"]))
    with closing(db_open(case.path)) as db:
        current = Book(db, 1, book)
        result = snapshot(current, window)
        case.assertEqual(result["exercise"]["checks"], [True] * 5)
        case.assertTrue(result["exercise"]["challenge"]["solved"])
        case.assertEqual(len(current.events("Pay detail")), 57)
        case.assertEqual(sum(trial(current).values()), 0)
        for key in ("arDifference", "apDifference"):
            case.assertEqual(result["stats"][key], 0)
    return len(files)


if __name__ == "__main__":
    case = Case()
    case.setUp()
    try:
        count = 0
        for scenario in SCENARIOS:
            count += review(case, scenario)
            print("PASS", scenario)
        verify(case.db)
        case.assertFalse(case.c.events())
        print("Reopened", len(SCENARIOS), "balanced books with all checks complete. Parsed", count, "PDFs.")
    finally:
        case.doCleanups()
