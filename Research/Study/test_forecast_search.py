from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

from forecast_runner import check_cache
from forecast_search import (COUNTS, KEYS, N, WINDOW, DAY, expected, loss, order, parameters, rank,
                             shortlist, verify)


def fixture(index=-1, stage=1):
    rows = []
    for case in sorted(expected(stage)):
        r = {**dict(zip(KEYS, case)), **{k: 0 for k in COUNTS}, "tape": "ff"}
        scene = r["scenario"]
        d = 240 if scene == "gap" else DAY
        r.update(observed=6*d, dayTwo=d, outside=10, dayTwoOutside=1)
        if r["policy"] == "fixed":
            if scene in ("up", "down", "rampUp", "rampDown", "reverse", "pulseUp", "pulseDown"):
                r["reactionSteps"] = WINDOW
            if scene.startswith(("brief", "pulse")):
                r["returnSteps"] = WINDOW
        rows.append(r)
    return dict(index=index, parameters=parameters(index), stage=stage, rows=rows)


class SearchTests(unittest.TestCase):
    def test_plans(self):
        for stage, count in [(1, 42), (2, 504)]:
            control = verify(fixture(-1, stage), stage, -1)
            self.assertEqual(len(control), count)
            equal = rank(fixture(0, stage), control)
            self.assertEqual(equal["priority"], "0")
            self.assertEqual(equal["sim_delta_low"], 0)
            self.assertEqual(equal["hov_delta_outside"], 0)
        self.assertEqual(len(expected(1) & expected(2)), 0)
        self.assertEqual(len({tuple(parameters(i)["change"].values()) for i in range(513)}), 513)
        self.assertRaises(ValueError, parameters, 513)

    def test_priority_does_not_cancel(self):
        original, candidate = fixture(), fixture(13)
        original["rows"][-1]["modelLow"] = 20
        candidate["rows"][0]["modelLow"] = 1
        candidate["rows"][1]["low"] = 2
        candidate["rows"][1]["veryLow"] = 1
        result = rank(candidate, verify(original, 1, -1))
        self.assertEqual(Fraction(result["priority"]), Fraction(100*(4+2*6+24), N*14))
        self.assertGreater(result["sim_delta_modelLow"], 0)
        self.assertLess(result["hov_delta_modelLow"], 0)
        self.assertLess(order(dict(index=90, priority="0", score=200)), order(result))

    def test_primary_and_tail_cost(self):
        original, candidate = fixture(), fixture(19)
        candidate["rows"][0]["outside"] += 1
        candidate["rows"][0]["rescues"] += 2
        original_arm = fixture(0)
        a = rank(original_arm, verify(original, 1, -1))
        b = rank(candidate, verify(original, 1, -1))
        delta = 100/N + 1.6
        self.assertAlmostEqual(b["sim_mean"] - a["sim_mean"], delta/14)
        baseline = sorted([loss(r) for r in original_arm["rows"][:14]], reverse=True)
        changed = sorted([loss(r) for r in candidate["rows"][:14]], reverse=True)
        tail = (sum(changed[:3]) - sum(baseline[:3])) / 3
        self.assertAlmostEqual(b["score"]-a["score"], (.65*delta/14 + .35*tail + 3*100/(N*14))/2)

    def test_loss_terms(self):
        row = dict(observed=1440, outside=144, low=10, veryLow=2, modelLow=20, modelVeryLow=3,
                   scenario="pulseDown", dayTwo=240, dayTwoOutside=12, reactionSteps=144,
                   returnSteps=216, falseShift=0, rescues=4, edits=2, prevented=1)
        expected_loss = (100*252/1440 + 100*128/N + 3.2 + 3 + .35 + 2.5 + 1.25)
        self.assertAlmostEqual(loss(row), expected_loss)
        self.assertAlmostEqual(loss(dict(row, scenario="stable", falseShift=1)), expected_loss - 1.25 + 3)

    def test_reject_corruption(self):
        control = verify(fixture(), 1, -1)
        for k, value in [("tape", "fe"), ("low", 1.2), ("dayTwo", 0), ("modelLow", N+1),
                         ("observed", N-1), ("edits", 4), ("falseShift", 1), ("reactionSteps", 0)]:
            with self.subTest(field=k):
                bad = fixture(1)
                bad["rows"][0][k] = value
                self.assertRaises(ValueError, rank, bad, control)
        bad = fixture(8)
        bad["parameters"]["change"]["reversal"] = .01
        self.assertRaises(ValueError, rank, bad, control)
        bad = fixture(8)
        bad["rows"][0] = bad["rows"][1]
        self.assertRaises(ValueError, rank, bad, control)
        bad = fixture(8)
        bad["rows"].pop()
        self.assertRaises(ValueError, rank, bad, control)

    def test_shortlist_includes_start_point_once(self):
        rows = [dict(index=i, priority="0", score=-i) for i in range(513)]
        self.assertEqual(shortlist(rows), [0] + list(range(489, 513)))
        for row in rows:
            row["score"] = 1
        self.assertEqual(shortlist(rows), list(range(24)))
        self.assertRaises(ValueError, shortlist, rows[1:])

    def test_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            binary = root / "placeholder"
            binary.write_bytes(b"first")
            target, _ = check_cache(root / "working", binary)
            check_cache(root / "working", target)
            binary.write_bytes(b"second")
            self.assertRaises(ValueError, check_cache, root / "working", binary)
            (root / "working/search-manifest.json").write_text("{}")
            self.assertRaises(ValueError, check_cache, root / "working", target)


if __name__ == "__main__":
    unittest.main()
