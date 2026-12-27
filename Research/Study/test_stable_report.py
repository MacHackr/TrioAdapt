from copy import deepcopy
from dataclasses import replace
from itertools import product
from unittest import TestCase
from unittest.mock import patch

from metrics import Case, SCENARIOS
from stable_report import matched, members


class Histories(TestCase):
    def setUp(self):
        self.c = Case("adapt", 3, 4101, "stable", "fixed")
        self.r = replace(self.c, arm="trio")
        self.data = {"sources": [dict(invariant="external", warmup="initial", scenario=s,
                                      policy=p, stimuli=s+"-event")
                                 for s, p in product(SCENARIOS, ("fixed", "standard"))]}

    def test_matched_histories_allow_different_controller_warmup(self):
        right = deepcopy(self.data)
        for word in right["sources"]:
            word["warmup"] = "reference"
        inputs = {}
        with patch("stable_report.evidence", side_effect=[({self.c: self.data}, "x"), ({self.r: right}, "y")]):
            self.assertEqual(matched("primary", "trio", inputs), {(3, 4101)})
        self.assertEqual(set(inputs.values()), {"x", "y"})

    def test_reject_partial_repeated_and_wrong_warmup(self):
        self.assertRaises(ValueError, members, {self.r: self.data}, "adapt")
        cases = {self.c: self.data, replace(self.c, policy="standard"): self.data}
        self.assertRaises(ValueError, members, cases, "adapt")
        for change in (dict(warmup="other"), dict(invariant="third"), dict(policy="standard")):
            test = deepcopy(self.data)
            test["sources"][0].update(change)
            self.assertRaises(ValueError, members, {self.c: test}, "adapt")

    def test_reject_different_drives_in_one_or_all_cells(self):
        for every in (True, False):
            right = deepcopy(self.data)
            for record in right["sources"] if every else right["sources"][-1:]:
                record["invariant" if every else "stimuli"] = "third"
            with patch("stable_report.evidence", side_effect=[({self.c: self.data}, "x"), ({self.r: right}, "y")]):
                self.assertRaises(ValueError, matched, "primary", "trio", {})
