from collections import Counter
import unittest
from unittest.mock import patch

from prefix import HEADER, WIDTH, audit_history, batch, split, virtual_rate


def sample(**changes):
    values = dict(cgm=123, reported=0, rescue=0, scale=1, factor=1, uncertainty=0,
                  state="reference", temp="", minutes="", rate=1, micro=0, meal=0, total=1/12)
    return {**values, **changes}


class PrefixChecks(unittest.TestCase):
    def test_cells(self):
        cases = batch("sigmoid", 3, 4101)
        self.assertEqual(len(set(cases)), WIDTH)
        self.assertEqual([x.policy for x in cases], ["fixed", "standard"]*5)
        self.assertEqual([x.scenario for x in cases[::2]], ["up", "down", "pulseUp", "pulseDown", "stable"])

    @patch("prefix.START", 1)
    def test_split_but_not_merge(self):
        for field in ("meal", "cgm", "scale", "rescue", "reported"):
            traces = [[sample(), sample(), sample()], [sample(), sample(**{field: 2}), sample()]]
            self.assertEqual(audit_history(traces, [[0, 0], [0, 1], [0, 1]]), Counter({2: 2, 1: 1}))
            for membership in ([[0, 0], [0, 1], [0, 0]], [[0, 0], [0, 0], [0, 1]]):
                with self.assertRaisesRegex(ValueError, "mismatch"):
                    audit_history(traces, membership)

    def test_substitutions(self):
        for key in ("factor", "state", "rate", "total", "micro", "uncertainty", "temp", "minutes"):
            with self.assertRaisesRegex(ValueError, "Conflicting"):
                audit_history([[sample()], [sample(**{key: 3})]], [[0, 0]])
        # Hidden state and the review event are intentionally outside the information set.
        traces = [[sample(plasma=92, review="stable")], [sample(plasma=94, review="none")]]
        self.assertEqual(audit_history(traces, [[0, 0]]), {1: 1})
        for malformed in ([[0, 1]], [[0]], [], [[False, False]], [[0.0, 0.0]]):
            with self.assertRaises(ValueError):
                audit_history(traces, malformed)

    def test_rate(self):
        active = virtual_rate(None, sample(rate=1.5, temp="1.5", minutes="15"))
        self.assertEqual(active, (1.5, 10))
        self.assertEqual(virtual_rate(active, sample(rate=1.5)), (1.5, 5))
        self.assertIsNone(virtual_rate(active, sample(temp="0.0", minutes="0")))
        self.assertIsNone(virtual_rate((1.5, 5), sample(rate=1.5)))
        for corrupted in (sample(), sample(temp="0"), sample(minutes="30"),
                          sample(temp="1", minutes="13"), sample(temp="nan", minutes="30")):
            with self.assertRaises(ValueError):
                virtual_rate(active, corrupted)

    @patch("prefix.LENGTH", 1)
    def test_framing(self):
        valid = (HEADER+b"values\n") * WIDTH
        self.assertEqual(len(split(valid)), WIDTH)
        for invalid in (valid[:-2]+b"\n\n", valid+b"extra\n", valid[1:], valid.replace(HEADER, b"a\n", 1)):
            with self.assertRaises(ValueError):
                split(invalid)
