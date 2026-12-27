from fractions import Fraction
from itertools import product
from unittest import TestCase

from campaign import OFFSETS, PLANS, cases
from inference import Pair
from offset_exact import PEOPLE, draw, quantile, within


class OffsetTests(TestCase):
    def test_paired_conditions_and_neutral_control(self):
        main = cases("offset", ["trio"])
        low = cases("offset-low", ["trio"])
        high = cases("offset-high", ["trio"])
        self.assertEqual(len(main), 80)
        self.assertEqual(set(main), set(low+high))
        self.assertEqual(len(cases("offset-neutral", ["combined"])), 40)
        self.assertEqual(len(set(c.subject for c in main)), 4)
        self.assertFalse(set(OFFSETS).intersection(PLANS))
        self.assertEqual(set(c.seed for c in low), {9301})
        self.assertEqual(set(c.seed for c in high), {9302})

    def test_both_initial_conditions_remain_together(self):
        groups = [Pair(s, n, {"edits": int(n == 9301)}, {"edits": int(n == 9302)})
                  for s, n in product(PEOPLE, OFFSETS["offset"])]
        self.assertEqual(draw("offset", groups, "edits"), (0, 0, 0))
        self.assertEqual(draw("offset-low", groups[::2], "edits"), (1, 1, 1))
        self.assertEqual(draw("offset-high", groups[1::2], "edits"), (-1, -1, -1))
        self.assertRaises(ValueError, draw, "offset", groups[::2], "edits")
        self.assertRaises(ValueError, draw, "offset", groups[1:]+groups[1:2], "edits")

    def test_one_outlier_all_draws(self):
        # The number of appearances of the first profile has frequencies 81, 108, 54, 12, 1.
        pairs = [Pair(s, 9301, {"edits": int(s == 401)}, {"edits": 0}) for s in PEOPLE]
        self.assertEqual(draw("offset-low", pairs, "edits"), (Fraction(1, 4), 0, Fraction(3, 4)))
        self.assertEqual(quantile(list(range(256)), Fraction(1, 40)), Fraction(51, 8))
        self.assertEqual(quantile(list(range(256)), Fraction(39, 40)), Fraction(1989, 8))

    def test_strictness_and_fractional_tick(self):
        self.assertFalse(within("edits", Fraction()))
        self.assertTrue(within("tir", Fraction()))
        self.assertFalse(within("tbr54", Fraction(1, 10000000)))
        data = [Pair(s, 9300, {"coverage": 100., "tir": 100*1001/1728},
                     {"coverage": 100., "tir": 100*1000/1728}) for s in PEOPLE]
        self.assertEqual(draw("offset-neutral", data, "tir"), (Fraction(100, 1728),)*3)
