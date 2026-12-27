from copy import deepcopy
from random import Random
from unittest import TestCase

from signal_persistence import clock, DAY, flags, joint, summarize


def demo():
    return {name: dict(preFactor=1, factors=[x]*DAY + [y]*(5*DAY))
            for name, x, y in (("up", 1.125, 1.125), ("down", .875, .875), ("stable", 1, 1),
                               ("pulseUp", 1.125, 1.1), ("pulseDown", .875, .9))}


class Windows(TestCase):
    def test_exact_threshold(self):
        for count in (57, 58):
            actual = summarize([True]*count + [False]*(72-count))
            self.assertEqual(actual["first_tick"], 72 if count == 58 else None)
            self.assertEqual(actual["permanent_tick"], actual["first_tick"])
            self.assertEqual(actual["transitions"], 0)
            self.assertIsNone(actual["holds24to48"])

    def test_brute(self):
        random = Random(606)
        for rate in (0, .66, .799, .801, .93, 1):
            flags = [random.random() < rate for _ in range(6*DAY)]
            brute = {i: sum(flags[i-72:i]) >= 58 for i in range(72, len(flags)+1)}
            good = [i for i in brute if brute[i]]
            permanent = next((i for i in brute if all(brute[j] for j in range(i, len(flags)+1))), None)
            losses = [i for i in brute if i > 72 and brute[i-1] and not brute[i]]
            summary = summarize(flags)
            self.assertEqual(summary["permanent_tick"], permanent)
            self.assertEqual(summary["first_tick"], good[0] if good else None)
            self.assertEqual(summary["first_loss_tick"], losses[0] if losses else None)
            self.assertEqual(summary["losses"], len(losses))
            self.assertEqual(summary["transitions"], sum(brute[i] != brute[i+1] for i in range(72, len(flags))))
            self.assertEqual(summary["holds24to48"], all(brute[j] for j in range(DAY, 2*DAY+1)))
            self.assertEqual(summary["holds24toEnd"], all(brute[j] for j in range(DAY, len(flags)+1)))

    def test_boundaries(self):
        for end in (DAY-1, DAY, 2*DAY, 2*DAY+1):
            flags = [True]*(6*DAY)
            flags[end-15:end] = [False]*15
            actual = summarize(flags)
            self.assertEqual(actual["first_loss_tick"], end)
            self.assertEqual(actual["permanent_tick"], end+58)
            self.assertEqual(actual["holds24to48"], int(end > 2*DAY))
            self.assertEqual(actual["holds48toEnd"], int(end <= DAY))
            self.assertEqual(actual["relapse"], 1)
        self.assertEqual(summarize([False]*(DAY-58)+[True]*58)["by24"], 1)
        self.assertIsNone(summarize([True]*72+[False]*15)["permanent_tick"])

    def test_incomplete(self):
        for flags in ([False]*71, [1]*72, [None]*100):
            with self.assertRaises(ValueError):
                summarize(flags)


class Matched(TestCase):
    def test_no_shift_and_tolerance(self):
        rows = demo()
        result = clock(rows)
        self.assertEqual(joint(result)["all_hold"], 1)
        self.assertIsNone(joint(result)["goal"])
        self.assertEqual(result["pulseUp", "return"]["first_tick"], 72)
        rows["stable"]["factors"][-58:] = [.875]*58
        self.assertEqual(joint(clock(rows))["quiet"], 0)
        rows["pulseUp"]["factors"][DAY:] = [1.10000000002]*(5*DAY)
        self.assertEqual(joint(clock(rows))["returns24"], 0)

    def test_missing_early_hit_never_returns_as_success(self):
        rows = demo()
        for key in ("pulseDown", "down"):
            rows[key]["factors"][:DAY] = [1]*DAY
        criteria = dict(up=dict(goal=1, six=1), down=dict(goal=0, six=1))
        actual = joint(clock(rows), criteria)
        self.assertEqual(actual["returns_hold"], 1)
        self.assertEqual(actual["pulse_then_hold"], 0)
        self.assertEqual(actual["all_first"], 0)
        self.assertEqual(actual["six_hold48"], 1)
        self.assertEqual(actual["six_hold24"], 0)
        self.assertEqual(actual["goal_hold48"], 0)

    def test_prefix_or_start_changed(self):
        for field in ("factors", "preFactor"):
            rows = deepcopy(demo())
            if field == "factors":
                rows["pulseDown"][field][DAY-1] += .00001
            else:
                rows["up"][field] = .999
            with self.assertRaises(ValueError):
                clock(rows)

    def test_bad_inputs(self):
        for bad in (False, 0, float("inf"), float("nan")):
            data = demo()["up"]
            data["factors"][-1] = bad
            with self.assertRaises(ValueError):
                flags(data, "up")
        with self.assertRaises(ValueError):
            flags(demo()["up"], "pulse")
