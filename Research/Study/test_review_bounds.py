"""TA-23. Independent enumeration, boundaries and forbidden feedback reuse."""
import unittest
from dataclasses import replace
from itertools import product

from review_bounds import (Day, FULL, GRID, MASKS, RULES, STANDARD, Rule, State, both, identify,
                           remaining, status, trace)

NORMAL = Day(0, 0, 0)
HIGH = Day(0, 0, 73)
LOW = Day(12, 0, 0)
N = (NORMAL,) * 6


def legal(seq, mask):
    """No production transition or recurrence used here."""
    if any(v and not mask & (1 << i) for i, v in enumerate(seq)):
        return False
    if any(x * y for x, y in zip(seq, seq[1:])):
        return False
    return all(-3 <= sum(seq[:i]) <= 3 for i in range(1, len(seq) + 1))


class ReviewBoundsTests(unittest.TestCase):
    def test_domain(self):
        self.assertEqual(len(set(GRID)), 81)
        self.assertEqual(sum(r.shifts == 1 for r in GRID), 8)
        self.assertEqual(sum(not r.shifts for r in GRID), 1)
        self.assertEqual(STANDARD.key, "12_3_73_2")
        for rule, low, high in ((STANDARD, 4, 25), (RULES["strict"], 2, 20), (RULES["lenient"], 6, 30)):
            for l in range(289):
                for v in set([0, min(2, l), min(3, l), l]):
                    for h in (0, 57, 58, 72, 73, 86, 87, 288 - l):
                        if h + l <= 288:
                            expected = (-1 if 100*l > low*288 or 100*v > 288 else
                                        1 if 100*h > 288*high and 100*l < 288 else 0)
                            self.assertEqual(rule.request(Day(l, v, h)), expected)

    def test_every_continuation_of_each_legal_prefix_on_every_calendar(self):
        for mask in MASKS:
            by_prefix = {}
            for seq in product((-1, 0, 1), repeat=5):
                if not legal(seq, mask):
                    continue
                total = sum(v != 0 for v in seq)
                for k in range(6):
                    by_prefix.setdefault(seq[:k], []).append(total)
            for head, totals in by_prefix.items():
                current = State(10 + sum(head), bool(head and head[-1]))
                done = sum(v != 0 for v in head)
                self.assertEqual(min(totals), done)
                self.assertEqual(max(totals), done + remaining(current, len(head), mask))

    def test_no_reentry_after_unknown(self):
        # The second day of this archive would contain a change. That day's observation is unavailable.
        daily = trace((Day(0, 0, 72), LOW, NORMAL, LOW, NORMAL, NORMAL), STANDARD)
        fixed = trace(daily.daily, STANDARD, 0)
        bound = identify([daily, fixed], Rule(12, 3, 72, 2))
        self.assertEqual((bound.actions, bound.first_change, len(bound.daily)), ("+", 1, 1))
        self.assertEqual((bound.lower, bound.upper, bound.complete), (1, 3, False))
        changed = trace((daily.daily[0],) + (HIGH,) * 5, STANDARD)
        self.assertEqual(bound, identify([changed, fixed], Rule(12, 3, 72, 2)))

    def test_drop_to_fixed(self):
        daily = trace((HIGH, LOW, NORMAL, LOW, NORMAL, LOW), STANDARD)
        fixed = trace((HIGH,) + N[1:], STANDARD, 0)
        emitted = identify([daily, fixed], Rule(12, 3, 74, 2))
        self.assertEqual((emitted.lower, emitted.upper, emitted.first_change), (0, 0, 1))
        self.assertTrue(emitted.complete)
        self.assertEqual(emitted.daily, fixed.daily)
        self.assertFalse(identify([daily], Rule(12, 3, 74, 2)).complete)

    def test_last_divergence_count_but_unknown_outcome(self):
        daily = trace(N[:4] + (HIGH, NORMAL), STANDARD)
        result = identify([daily], Rule(12, 3, 74, 2))
        self.assertEqual((result.actions, result.lower, result.upper), (".....", 0, 0))
        self.assertFalse(result.complete)
        self.assertEqual(result.first_change, 5)
        self.assertEqual(len(result.daily), 5)

    def test_trigger_without_action_is_invisible(self):
        daily = trace((HIGH, LOW, HIGH, LOW, HIGH, LOW), STANDARD)
        self.assertEqual(daily.events, ("up", "blocked", "up", "blocked", "up"))
        same = identify([daily], Rule(13, 3, 73, 2))
        self.assertTrue(same.complete)
        self.assertEqual((same.actions, same.first_change), ("+.+.+", 0))
        self.assertEqual(trace((LOW,) * 6, STANDARD, 10).actions, ".-.-.")
        self.assertEqual(State(13).advance(1, True)[2], "limit")
        self.assertEqual(State(7).advance(-1, True)[2], "limit")

    def test_sparse_calendar_and_held_out(self):
        row = trace((HIGH,) * 6, STANDARD)
        result = identify([row], STANDARD, 0b01010)
        self.assertEqual((result.lower, result.upper), (0, 2))
        result.verify(trace((HIGH,) * 6, STANDARD, 0b01010))
        with self.assertRaisesRegex(ValueError, "Held-out"):
            result.verify(row)
        with self.assertRaisesRegex(ValueError, "Held-out"):
            result.verify(trace(N, STANDARD))
        with self.assertRaisesRegex(ValueError, "Held-out"):
            replace(result, upper=1).verify(trace((HIGH,) * 6, STANDARD, 0b01010))

    def test_matching_history_requires_equal_last_day(self):
        first = trace(N, STANDARD)
        other = trace(N[:5] + (HIGH,), STANDARD, 0)
        with self.assertRaisesRegex(ValueError, "Different daily"):
            identify([first, other], STANDARD)
        with self.assertRaisesRegex(ValueError, "Missing"):
            identify([], STANDARD)
        for invalid in (-1, 32, True, 2.0):
            with self.assertRaises(ValueError):
                identify([first], STANDARD, invalid)
        for invalid in (N[:-1], (Day(2, 3, 0),) * 6, (Day(2, 1, 287),) * 6):
            with self.assertRaises(ValueError):
                trace(invalid, STANDARD)

    def test_joint_rule(self):
        self.assertEqual(status(-2, -1), "guaranteed")
        self.assertEqual(status(0, 1), "excluded")
        self.assertEqual(status(-1, 0), "undetermined")
        with self.assertRaises(ValueError):
            status(1, 0)
        for a, b in product(("guaranteed", "excluded", "undetermined"), repeat=2):
            self.assertEqual(both(a, b) == "guaranteed", a == b == "guaranteed")
            self.assertEqual(both(a, b) == "excluded", "excluded" in (a, b))


if __name__ == "__main__":
    unittest.main()
