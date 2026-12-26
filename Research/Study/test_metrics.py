from unittest import TestCase

from campaign import cases
from metrics import DAY, HOUR, WINDOW, episodes, exposure, first_sustained, parse, timing


class MetricTests(TestCase):
    def test_strict_boundaries_and_missingness(self):
        x = exposure([53, 54, 69, 70, 180, 181, 250, 251, None])
        self.assertEqual(x["tir"], 25)
        self.assertEqual(x["tbr70"], 37.5)
        self.assertEqual(x["tbr54"], 12.5)
        self.assertEqual(x["tar180"], 37.5)
        self.assertEqual(x["tar250"], 12.5)
        self.assertAlmostEqual(x["coverage"], 800 / 9)
        self.assertRaises(ValueError, exposure, [None])

    def test_episodes(self):
        self.assertEqual(episodes([60, 60, None, 60, 60, 60, 70, 50, 50, 50, 50]), (2, 20))

    def test_completed_window(self):
        self.assertIsNone(first_sustained([True] * (WINDOW - 1)))
        self.assertIsNone(first_sustained([True] * 57 + [False] * 15))
        self.assertEqual(first_sustained([False] * 14 + [True] * 58), 6)
        self.assertEqual(first_sustained([False] * 26 + [True] * 58), 7)

    def test_censoring_and_direction(self):
        t = timing("up", [1.01] * 6 * DAY, 1)
        self.assertIsNone(t["response_h"])
        self.assertEqual(t["hit144"], 0)
        t = timing("down", [0.87] * 6 * DAY, 1)
        self.assertEqual(t["response_h"], 6)
        self.assertEqual(t["hit24"], 1)
        self.assertIsNone(timing("pulseDown", [1] * DAY + [0.75] * DAY, 1)["response_h"])

    def test_temporary_return_and_negative_control(self):
        t = timing("pulseUp", [1.2] * DAY + [1.0] * DAY, 1)
        self.assertEqual(t["return_h"], 6)
        self.assertEqual(timing("stable", [1.2] * (6 * HOUR), 1)["false_shift"], 1)
        self.assertEqual(timing("stable", [1.2] * (6 * HOUR), 1.2)["false_shift"], 0)

    def test_disjoint_design_and_counts(self):
        a = cases("pilot", ["trio"])
        b = cases("primary", ["trio"])
        self.assertEqual(len(b), 320)
        self.assertFalse({x.subject for x in a} & {x.subject for x in b})
        self.assertFalse({x.seed for x in a} & {x.seed for x in b})
        self.assertRaises(ValueError, parse, b"step,cgm\n0,100\n")

    def test_transfer_changes_the_population_and_phase_but_keeps_the_endpoint_cells(self):
        a = cases("primary", ["trio"])
        b = cases("transfer", ["trio"])
        self.assertEqual(len(b), 160)
        self.assertEqual(len(set(b)), 160)
        self.assertEqual({x.subject for x in b}, set(range(101, 109)))
        self.assertEqual({x.seed for x in b}, {8101, 8102})
        self.assertEqual({(x.scenario, x.policy, x.option) for x in a},
                         {(x.scenario, x.policy, x.option) for x in b})
