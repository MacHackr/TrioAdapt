from itertools import product
import unittest

from assignment_bounds import KEYS, ROOT, bound, exact, load


class BoundTests(unittest.TestCase):
    def test_strict_change_and_tied_target(self):
        def tie(metric):
            x = ("up","standard",metric)
            data = {(arm,3,1,*x):1 for arm in ("trio","a")}
            return bound(data,[3],[1],["a"],x)
        self.assertTrue(tie("tir")["feasible"])
        self.assertTrue(tie("tbr54")["feasible"])
        self.assertFalse(tie("edits")["feasible"])

    def test_one_choice_across_seeds(self):
        arms,people,seeds = ("a","b"), (3,4), (1,2)
        for key in [("up","fixed","tir"),("down","fixed","tbr70")]:
            data = {(arm,i,z,*key):10 for arm,i,z in product(["trio",*arms], people, seeds)}
            for pair,value in [(("a",3,1),20),(("b",3,2),18),(("a",4,1),8),(("b",4,2),6)]:
                data[*pair,*key] = value
            values = [sum(data[picks[j],i,z,*key] - 10 for j,i in enumerate(people) for z in seeds)
                      for picks in product(arms,repeat=2)]
            record = bound(data,people,seeds,arms,key)
            self.assertEqual(record["total"], (max if key[2]=="tir" else min)(values))

    def test_primary_upper_bound(self):
        data = load("primary",ROOT)
        rows = [bound(*data,key) for key in KEYS]
        self.assertEqual([(r["policy"],r["total"]) for r in rows if not r["feasible"]],
                         [("fixed",-73),("standard",-9)])

    def test_invalid_decimal_or_count(self):
        for value in ("0.1","NaN","-1","100.1"):
            self.assertRaises(ValueError,exact,value,"tir")
        self.assertRaises(ValueError,exact,"0.5","edits")
        self.assertEqual(exact("50","tir"),864)


if __name__ == "__main__":
    unittest.main()
