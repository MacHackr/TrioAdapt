from dataclasses import replace
from unittest import TestCase

from metrics import Case, DAY
from necessity import Branch, N, loss_vector
from schedule_bounds import groups, pair, summarize


def control(out, edits=0, signal="same", low=0):
    row = dict(tir=100*(N-out)/N, tbr70=100*low/N, tbr54=0, plasma_tir=100, plasma_tbr70=0, plasma_tbr54=0,
               stimuli=signal, coverage=100, plasma_coverage=100, rescues=0, edits=edits)
    for i in range(1, 7):
        row[f"d{i}_tir"] = 100*(DAY-out)/DAY if i == 1 else 100
        row[f"d{i}_tbr70"] = 100*low/DAY if i == 1 else 0
        row[f"d{i}_tbr54"] = 0
    return row


def both(c, a, b):
    return {c: a, replace(c, policy="standard"): b}


class CounterfactualBoundTests(TestCase):
    def setUp(self):
        self.x = Case("regime", 401, 9301, "down", "fixed")
        self.base = replace(self.x, arm="trio")
        self.target = both(self.base, control(16), control(8, 2))

    def test_exact_oracle_can_resolve_a_case_open_under_endpoints(self):
        values = both(self.x, control(22), control(11, 2))
        branches = [Branch(0, 5, 0, loss_vector(control(22))), Branch(1, 5, 1, loss_vector(control(5))),
                    Branch(4, 5, 4, loss_vector(control(5))), Branch(5, 5, 5, loss_vector(control(11)))]
        scores = pair(self.x, values, self.target, branches)
        self.assertEqual(len(scores), 6)
        own = summarize([scores[0]], 1)
        self.assertEqual((own["lower"], own["upper"], own["best_low"], own["best_high"]), (1, 2, 1, 1))
        self.assertEqual((own["best_avoidable_min"], own["best_avoidable_max"]), (1, 1))
        shared = summarize([scores[1]], 1)
        self.assertEqual((shared["lower"], shared["upper"], shared["best_low"], shared["best_high"]), (None, None, 1, 1))
        self.assertEqual((shared["bound_open"], shared["comparison_overlap"]), (1, 1))
        self.assertEqual((scores[1]["witness"], scores[1]["feasible"], scores[1]["patterns"]), (1, 16, 2))
        self.assertEqual(shared["vs_daily_tir"], -1100/N)
        self.assertEqual(shared["vs_target_tir"], -1400/N)
        self.assertIsNone(shared["best_avoidable_min"])
        self.assertRaises(ValueError, pair, self.x, values, self.target)
        self.assertRaises(ValueError, pair, self.x, values, self.target, branches[:-1])
        self.assertRaises(ValueError, summarize, [scores[1], scores[1]], 2)

    def test_same_target_may_guarantee_fewer_or_be_impossible(self):
        few = both(self.x, control(7), control(7))
        scores = pair(self.x, few, self.target, [Branch(0, 0, 0, loss_vector(control(7)))])
        self.assertEqual(scores[1]["comparison"], "fewer")
        self.assertEqual(scores[1]["feasible"], 32)
        poor = both(self.x, control(7, low=1), control(7, low=1))
        rows = pair(self.x, poor, self.target, [Branch(0, 0, 0, loss_vector(control(7, low=1)))])
        self.assertEqual(rows[1]["comparison"], "impossible")
        self.assertEqual(rows[1]["best_low"], None)
        self.assertEqual(rows[1]["feasible"], 0)
        self.assertEqual(rows[1]["ticks_target_tbr70"], 1)
        self.assertEqual(rows[1]["ticks_target_tir"], 1)
        self.assertRaises(ValueError, pair, self.x, few, self.target, [Branch(0, 0, 0, loss_vector(control(6)))])

    def test_unknown_counts_do_not_disappear_in_a_group(self):
        dyn = replace(self.x, arm="sigmoid")
        first = pair(dyn, both(dyn, control(9), control(10, 1)), self.target)[1]
        other = replace(dyn, seed=9302)
        second = pair(other, both(other, control(7), control(7)),
                      both(replace(other, arm="trio"), control(16), control(8, 2)))[1]
        cells = groups("offset", [first, second], 2)
        self.assertEqual([x["plan"] for x in cells], ["offset", "offset-low", "offset-high"])
        self.assertEqual(cells[0]["profiles"], 1)
        self.assertEqual(cells[0]["histories"], 2)
        self.assertEqual(cells[0]["best_open"], 1)
        self.assertIsNone(cells[0]["best_high"])
        self.assertIsNone(cells[0]["best_low"])
        self.assertEqual(cells[0]["fixed_percent"], 50)
        self.assertEqual(cells[-1]["best_high"], 0)
        self.assertEqual(cells[-1]["comparison_fewer"], 1)

    def test_common_original_only(self):
        rows = pair(self.base, self.target, self.target)
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(r["comparison"] == "reference" for r in rows))
        self.assertEqual(summarize(rows[:1], 1)["bound_avoidable_max"], 1)
        other = both(self.base, control(16, signal="different"), control(8, 2, signal="different"))
        self.assertRaises(ValueError, pair, self.base, other, self.target)
