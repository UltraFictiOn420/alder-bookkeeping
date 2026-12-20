from .test_kernel import Case, OPEN
from alder.core import Problem, Book
from alder.workflow import snapshot
from alder.practice import SCENARIOS,LESSONS
from alder.service import list_books

class Learning(Case):
    def test_practice(self):
        self.do("journal",**OPEN)
        self.assertRaises(Problem,self.do,"reset",confirm="RESET")
        book=self.do("practice",scenario="Studio")["book"]
        def state():
            return snapshot(Book(self.db,1,book),{"start":"2020-01-01","end":"2035-01-01"})
        self.assertGreater(state()["stats"]["ar"],0)
        self.assertFalse(self.do("answer",book=book,id=1,answer=1)["correct"])
        self.assertTrue(self.do("answer",book=book,id=1,answer=2)["correct"])
        self.assertTrue(state()["lessons"][0]["passed"])
        new=self.do("reset",book=book,confirm="RESET")["book"]
        self.assertRaises(Problem,state)
        self.check("1000",100000)
        self.assertEqual(len(list_books(self.db,1)),2)
        self.assertFalse(Book(self.db,1,new).events("Attempt"))

    def test_variants(self):
        for name in SCENARIOS:
            b=self.do("practice",scenario=name)["book"]
            s=snapshot(Book(self.db,1,b),{"start":"2020-01-01","end":"2040-01-01"})
            self.assertEqual(s["stats"]["apDifference"],0)
            self.assertEqual(s["stats"]["arDifference"],0)

