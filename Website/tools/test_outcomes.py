from copy import deepcopy
import unittest

from alternatives import ARMS, alternative
from outcomes import block, evaluated, report, show


class OutcomeTableTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.primary = [alternative("primary",name) for name in ARMS["primary"]]

    def test_exact_direction_without_rounding_to_zero(self):
        self.assertEqual(show(0), "0")
        self.assertEqual(show(-.00001),"↓ unter 0,001")
        self.assertEqual(show(.00001),"↑ unter 0,001")
        entry = {"data":{"up-standard":{"tbr70":[.00001,0,.00001,-1,1]}}}
        self.assertEqual(evaluated(entry,"up","standard","tbr70"),("**↑ unter 0,001**",0,0))

    def test_edits_must_be_strict(self):
        item = {"pairs":8, "data":{"down-standard":{"edits":[.5,.5,0,-1,0]}}}
        self.assertEqual(evaluated(item,"down","standard","edits"),("**4 / 4**",0,0))
        item["pairs"] = 7
        with self.assertRaises(ValueError):
            evaluated(item,"down","standard","edits")

    def test_fixed_then_daily(self):
        up, down = block(self.primary[0])
        self.assertIn("5 / 8 | +1,226 · +1,204 |",up)
        self.assertIn("6 / 9 | **−0,275** · **−0,148** |",down)
        self.assertTrue(all(line.endswith("12 · 7 |") for line in (up,down)))

    def test_missing_arm_and_changed_score(self):
        self.assertIn("Keiner der 7 Vergleiche",report({"primary":self.primary}).decode())
        with self.assertRaises(ValueError):
            report({"primary":self.primary[:-1]})
        item = deepcopy(self.primary[0])
        item["passes"][1] += 1
        with self.assertRaises(ValueError):
            block(item)

    def test_differences_must_agree(self):
        item = deepcopy(self.primary[0])
        item["data"]["down-fixed"]["tir"][0] += .2
        with self.assertRaises(ValueError):
            block(item)


if __name__ == "__main__":
    unittest.main()
