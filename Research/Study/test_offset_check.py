from unittest import TestCase
from math import isclose

from metrics import Case, DAY, LENGTH, START
from offset_check import grid, need, stimuli, unrounded, validate_tape, SWIFT


class OffsetCheckTests(TestCase):
    def test_examples_from_existing_profile(self):
        steady = unrounded(101, SWIFT/"Hovorka.swift")
        self.assertTrue(0 < steady < 4)
        low, center, high = (grid(steady, i)[10] for i in (9301, 9300, 9302))
        self.assertLess(low["hourly"], center["hourly"])
        self.assertGreater(high["hourly"], center["hourly"])
        self.assertGreater(low["sensitivity"], high["sensitivity"])
        self.assertGreater(low["gramsPerUnit"], high["gramsPerUnit"])
        self.assertTrue(isclose(center["hourly"], steady, rel_tol=0, abs_tol=.025))
        self.assertRaises(ValueError, unrounded, 103, SWIFT/"Hovorka.swift")
        self.assertRaises(ValueError, grid, 50., 9301)

    def test_stationary_disturbance_and_pulse(self):
        for s in ("up", "down", "stable", "pulseUp", "pulseDown"):
            self.assertEqual(need(s, 575), 1)
        self.assertEqual(need("pulseUp", 576), 1.25)
        self.assertEqual(need("pulseDown", 863), .75)
        self.assertEqual(need("pulseDown", 864), 1.)
        self.assertEqual(need("down", 864), .75)
        self.assertEqual(need("up", 2303), 1.25)

    def test_rotation_does_not_move_sensor_noise(self):
        first = stimuli(101, 0)
        second = stimuli(101, 95)
        self.assertEqual(len(first), LENGTH)
        self.assertEqual(sum(r[0] > 0 for r in first), 24)
        self.assertEqual([x[-1] for x in first], [x[-1] for x in second])
        for t in range(LENGTH):
            i = (t//DAY)*DAY + (t+19) % DAY
            self.assertEqual(first[i][:2], second[t][:2])
        self.assertNotEqual(first, stimuli(101, 0, 9301))

    def test_hidden_and_observed_consistency(self):
        case = Case("memory", 101, 9301, "stable", "fixed")
        rows = [dict(grams=x, reported=y, noise=e, peripheral=1, hepatic=1, absorption=1, cgm=120)
                for x, y, e in stimuli(101, 95)]
        validate_tape(case, rows, 95)
        for key, value in (("noise", 900.), ("reported", 120), ("cgm", None), ("peripheral", 1.1)):
            altered = list(rows)
            altered[START] = {**rows[START], key: value}
            self.assertRaises(ValueError, validate_tape, case, altered, 95)
        self.assertRaises(ValueError, validate_tape, case, rows[:-1], 95)
        self.assertRaises(ValueError, validate_tape, case, rows, 95, 9301)
