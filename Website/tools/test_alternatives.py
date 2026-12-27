from copy import deepcopy
import unittest

import alternatives
import study


class AlternativeTests(unittest.TestCase):
    def test_strict_and_weak_criteria(self):
        same = dict(difference=0,lo=0,hi=0)
        self.assertEqual(alternatives.criterion("edits",same), (False,"contradicts"))
        for name in ("tbr70","tbr54","tir"):
            self.assertEqual(alternatives.criterion(name,same), (True,"meets"))
        uncertain = dict(difference=-.1,lo=-.2,hi=0)
        self.assertEqual(alternatives.criterion("edits",uncertain),(True,"uncertain"))
        self.assertEqual(alternatives.criterion("tir",uncertain),(False,"uncertain"))
        with self.assertRaises(ValueError):
            alternatives.criterion("rescues",same)
        with self.assertRaises(ValueError):
            alternatives.criterion("tbr70",{**same,"lo":1})

    def test_misplaced_result(self):
        table = study.comparison()
        self.assertEqual(alternatives.verify_checks(table), [12,7])
        marked = deepcopy(table)
        marked["stable-standard"]["edits"]["point"] = False
        with self.assertRaisesRegex(ValueError,"wrong outcome"):
            alternatives.verify_checks(marked)
        table["down-standard"]["tir"]["point"] = True
        with self.assertRaisesRegex(ValueError,"classification"):
            alternatives.verify_checks(table)

    def test_incomplete_arm(self):
        meta,data = alternatives.offsets()
        [one] = [row for row in meta if row["plan"] == "offset" and row["left"] == "regime"]
        cells = [row for row in data if row["plan"] == "offset" and row["left_arm"] == "regime"]
        def compute(records,n=8):
            return study.checked_comparison(one,records,"offset","regime","trio",4,n,alternatives.MEASURES)
        self.assertEqual(alternatives.verify_checks(compute(cells)),[8,5])
        with self.assertRaises(ValueError):
            compute(cells,n=4)
        with self.assertRaises(ValueError):
            compute(cells[1:])
        with self.assertRaises(ValueError):
            compute([cells[0],*cells])

    def test_common_pattern_in_main_sample(self):
        # This sentence is shown next to the exploratory table, never to the other cohorts.
        self.assertEqual(len(alternatives.ARMS["primary"]),7)
        for arm in alternatives.ARMS["primary"]:
            result = alternatives.alternative("primary",arm)
            for s in ("up","down"):
                self.assertLess(result["data"][s+"-standard"]["edits"][2],0)
            for p in ("fixed","standard"):
                for m in ("tir","tbr70","tbr54"):
                    self.assertLess(result["data"]["down-"+p][m][2],0)

    def test_published_results(self):
        for plan,arm,expected in [("primary","adapt",[12,7]),("validation","combined",[10,7]),
                                  ("coordination","memory",[13,9]),("offset","regime",[8,5])]:
            result = alternatives.alternative(plan,arm)
            self.assertEqual(result["passes"],expected)
            self.assertEqual(result["right"],"trio")
            self.assertEqual(len(result["data"]),10)
            self.assertEqual(len(result["sha256"]),64)


if __name__ == "__main__":
    unittest.main()
