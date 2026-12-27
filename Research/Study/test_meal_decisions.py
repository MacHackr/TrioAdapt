from unittest import TestCase
from unittest.mock import patch

from meal_audit import plan
from meal_decisions import choices, decide, forests, nominal, predict, ratio, resting
from meal_freeze import swift
from metrics import Case


class MealDecisionTests(TestCase):
    def test_equilibrium_and_grid(self):
        for kg, t, d, p in ((65, 1, 1, .6), (83, .67, .82, 1.15), (90, 1.18, 1.02, .87)):
            i = resting(kg, t, d, p)/(.138*.12*kg*.06)
            net = (.0161*(1-.052*p*i)-.0097)/.16-.00512*t*i*(120/18.0156)/(1+.066/(.00082*d*i))
            self.assertAlmostEqual(net, 0, places=14)
        self.assertEqual([ratio(i) for i in (1, 2, 901, 902, 903, 904)], [10, 8, 19, 16, 25, 15])
        self.assertEqual(nominal(1, dict(reported=50, scale=1)), 100)
        self.assertEqual(nominal(2, dict(reported=220, scale=1)), 300)
        self.assertRaises(ValueError, ratio, 911)

    def test_leaf_and_split(self):
        left = [1, 2, 3, 4, 5, 6]
        right = [7, 8, 9, 0, 1, 2]
        tree = [[0, 80, 1, 2], left, right]
        self.assertEqual(predict([80], [tree]), left)
        self.assertEqual(predict([81], [tree, tree]), [x+x for x in right])
        self.assertRaises(ValueError, predict, [1], [[[0, 1, 0, 0]]])
        self.assertEqual([len(x) for x in forests()], [48, 48])

    @patch("meal_decisions.predict")
    def test_protect_ties_and_missing(self, evaluate):
        evaluate.return_value = [-1, 0, -1, 0, 1, 0]
        self.assertEqual(decide("memory", 0, [0]*41), 0)
        evaluate.assert_not_called()
        self.assertEqual(decide("memory", 0, [110]*41), 1)
        self.assertEqual(decide("current", 0, [110]*41), 1)
        self.assertEqual(len(evaluate.call_args[0][0]), 3)
        self.assertEqual(decide("memory", 2, [110]*41), 0)
        evaluate.return_value = [0]*6
        self.assertEqual(decide("current", 0, [120]*41), 0)

    @patch("meal_decisions.parse")
    def test_counterfeit_evidence(self, parse):
        c = Case("constant", 1, 9061, "stable", "standard", "development")
        parse.return_value = [dict(step=0, cgm=120, reported=50, scale=1, meal=4.4, rate=1, rescue=0)]
        self.assertEqual(choices(c, -2, b"", b"[[0,100,1]]"), ([0, 1, 0, 0], [0]*4))
        for evidence in (b"[]", b"[[0,100,2]]", b"[[0,101,1]]", b"[[0,100,true]]", b"[[1,100,1]]"):
            self.assertRaises(ValueError, choices, c, -2, b"", evidence)
        parse.return_value[0]["meal"] = 4.35
        self.assertRaises(ValueError, choices, c, -2, b"", b"[[0,100,1]]")

    def test_schedule(self):
        for i in range(9):
            self.assertIn(f"selectedIndex = {i}".encode(), swift(i))
            batch = plan(i)
            self.assertEqual(len(set(batch)), 672)
            self.assertEqual({index for c, index in batch if c.arm in ("current", "memory")}, {i})
        for i in (True, 1.25, 9, -1):
            self.assertRaises(ValueError, swift, i)
