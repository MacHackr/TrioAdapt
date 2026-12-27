from itertools import product
from random import Random
import unittest

from notice import review
from review_bound import DAY, HORIZONS, UP, DOWN, decision, feasible, model, possibilities, swift


class TestBounds(unittest.TestCase):
    def test_examples_touching_equalities(self):
        # With 275 observed values, 11/275 is exactly 4%, 12/275 is larger.
        self.assertEqual(decision(275, 11, 0, 0), 0)
        self.assertEqual(decision(275, 12, 0, 0), DOWN)
        self.assertEqual(decision(284, 0, 0, 71), 0)
        self.assertEqual(decision(284, 0, 0, 72), UP)
        self.assertEqual(decision(284, 3, 0, 72), 0)
        self.assertEqual(decision(284, 2, 0, 72), UP)
        self.assertEqual(decision(288, 3, 3, 101), DOWN)
        self.assertEqual(decision(259, 8, 8, 88), 0)
        self.assertEqual(feasible(258, 8, 8, 88, 2, False), DOWN)
        self.assertEqual(feasible(257, 8, 8, 88, 2, False), 0)
        self.assertEqual(feasible(258, 8, 8, 88, 2, True), 0)
        self.assertEqual(feasible(286, 0, 0, 71, 2, False), UP)
        self.assertEqual(feasible(286, 1, 1, 71, 2, False), UP | DOWN)

    def test_witnesses_at_all_horizons(self):
        gen = Random(20261227)
        for minutes in HORIZONS:
            remaining = minutes//5
            for _ in range(50):
                n = DAY - remaining
                prefix = [gen.choice([39, 53, 54, 69, 70, 180, 181, 400, None]) for _ in range(n)]
                for _ in range(gen.randrange(0, n+1)):
                    prefix[gen.randrange(n)] = 125
                for locked in (False, True):
                    actual = possibilities(prefix, minutes, locked)
                    expected = 0
                    for value, event, flag in [(39, "down", DOWN), (400, "up", UP)]:
                        if review(prefix+[value]*remaining, locked, 10) == event:
                            expected |= flag
                    self.assertEqual(actual, expected)

    def test_full_suffix_including_all_threshold_ties_and_missing(self):
        for lead in (0, 5, 10, 15):
            r = lead//5
            for low, very, high, missing in ((0, 0, 0, 0), (1, 1, 71, 0), (10, 1, 75, 4), (0, 0, 64, 28),
                                             (0, 0, 85, 29), (11, 2, 62, 20), (2, 0, 72, 0)):
                prefix = ([49]*very + [54]*(low-very) + [181]*high + [None]*missing
                          + [70]*(DAY-r-low-high-missing))
                possible = 0
                for rest in product((39, 53, 54, 69, 70, 180, 181, 400, None), repeat=r):
                    final = review(prefix+list(rest), False, 10)
                    possible |= {"up": UP, "down": DOWN}.get(final, 0)
                self.assertEqual(possibilities(prefix, lead, False), possible)
                self.assertEqual(possibilities(prefix, lead, True), 0)

    def test_first_selective_time(self):
        for lead in HORIZONS[:-3]:
            self.assertTrue(possibilities([110]*(DAY-lead//5), lead, False) & DOWN)
        self.assertEqual(possibilities([110]*(DAY-2), 10, False), 0)
        self.assertEqual(possibilities([110]*(DAY-2-29)+[None]*29, 10, False), 0)
        with self.assertRaises(ValueError):
            possibilities([110]*DAY, 10, False)
        with self.assertRaises(ValueError):
            possibilities([110]*(DAY-2), 10, 0)
        with self.assertRaises(ValueError):
            possibilities([110]*(DAY-2), 12, False)

    def test_derived_priority_is_separate_and_pooled(self):
        weights, groups = model()
        self.assertEqual((groups["down"]["n"], groups["up"]["n"]), (204, 185))
        self.assertEqual((groups["down"]["index"], groups["up"]["index"]), (10, 9))
        source = swift(groups)
        for direction in ("up", "down"):
            self.assertIn(str(weights[direction]["threshold"]).encode(), source)
            self.assertEqual(len(weights[direction]["weights"]), 44)
            self.assertIn(f"base.{direction}.weights".encode(), source)


if __name__ == "__main__":
    unittest.main()
