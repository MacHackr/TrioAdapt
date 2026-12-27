"""TA-01 additional series. Tests use artificial rows or inputs, no proposed treatment settings."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from campaign import cases
from prefix import HEADER, audit_history
from sensitivity_batch import bridge, paths, split
from sensitivity_direct import LATE, PLANS, WIDTH, groups
from sensitivity_series import complete
from test_prefix import sample


class SensitivityChecks(unittest.TestCase):
    def test_exact_program_inputs(self):
        for plan in PLANS:
            parts = groups(plan)
            self.assertEqual(len(parts), 16)
            self.assertTrue(all(len(item) == WIDTH[plan] for item in parts))
            self.assertEqual([c for cell in parts for c in cell], cases(plan, ("trio",)))
            self.assertEqual(len(set(c.subject for cell in parts for c in cell)), 8)
            self.assertTrue(set(LATE[plan]) <= set(parts[-1]))
        self.assertEqual([c.policy for c in groups("settings")[0]], ["strict", "lenient"]*2)
        self.assertEqual(len({c.scenario for c in groups("stress")[0]}), 16)

    def test_nominal_reference(self):
        self.assertEqual(bridge(), "3abceba82b6cb3126075fc91ceb597d381eb3db364f8a7c003b02b89de8b9f25")

    @patch("sensitivity_batch.LENGTH", 1)
    def test_incomplete_or_extra(self):
        for n in (4, 16):
            raw = (HEADER+b"row\n")*n
            self.assertEqual(split(raw, n), [HEADER+b"row\n"]*n)
            for x in (raw[:-1], raw+b"\n", raw[1:], raw+HEADER+b"row\n"):
                with self.assertRaises(ValueError):
                    split(x, n)

    @patch("prefix.START", 1)
    def test_no_reunion_after_a_gap_or_review_change(self):
        for extreme in (sample(cgm=None), sample(scale=1.1)):
            data = [[sample(), sample(), sample()] for _ in range(16)]
            data[-1][1] = extreme
            equal, branch = [0]*16, [0]*15+[1]
            self.assertEqual(audit_history(data, [equal, branch, branch]), {1: 1, 2: 2})
            for wrong in ([equal, equal, branch], [equal, branch, equal]):
                with self.assertRaises(ValueError):
                    audit_history(data, wrong)

    def test_only_complete_profiles(self):
        for plan in PLANS:
            parts = groups(plan)
            with tempfile.TemporaryDirectory() as path:
                p = Path(path)
                (p/"histories").mkdir()
                for i in (0, 3, 2):
                    paths(p, parts[i])[0].touch()
                self.assertEqual(complete(parts, p), [])
                paths(p, parts[1])[0].touch()
                self.assertEqual(complete(parts, p), parts[:4])
                paths(p, parts[4])[0].touch()
                self.assertEqual(complete(parts, p), parts[:4])


if __name__ == "__main__":
    unittest.main()
