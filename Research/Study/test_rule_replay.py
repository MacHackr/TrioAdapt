from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from original_replay import Record
from review_bounds import GRID, STANDARD
from rule_build import BASELINE, DIGEST, FILE, REVISION
from rule_controls import CONTROLS, SPOT
from rule_replay import AFTER, acquire, filename, play, require_receipt
from test_rule_evidence import launch


class RuleReplayTests(TestCase):
    def setUp(self):
        self.trials = {case: Record(case, dict(sha256=str(i)*64)) for i, case in enumerate(CONTROLS)}
        inputs = {"original": "test"}
        self.receipt = dict(build=dict(study=REVISION, reference=BASELINE, before=DIGEST, after=AFTER,
                                       source=str(FILE), original_sources=73, binary="a"*64, compiler=["test"]),
                            inputs=inputs, checks=[dict(case=c.key, sha256=str(i)*64, bytes=123)
                                                   for i, c in enumerate(CONTROLS)], rule=STANDARD.key)
        self.args = (self.trials, inputs)

    def test_require_the_original_observer_and_its_direct_witnesses(self):
        require_receipt(self.receipt, *self.args)
        for key in ("study", "reference", "source", "before", "after", "original_sources", "binary", "compiler"):
            changed = deepcopy(self.receipt)
            changed["build"][key] = ""
            self.assertRaises(ValueError, require_receipt, changed, *self.args)
        for key, wrong in (("rule", SPOT.key), ("inputs", {}), ("checks", self.receipt["checks"][::-1]),
                           ("checks", self.receipt["checks"][:1])):
            self.assertRaises(ValueError, require_receipt, dict(self.receipt, **{key: wrong}), *self.args)

    def test_distinct_immutable_locations(self):
        paths = {filename(case, r, s) for case in CONTROLS for r in GRID for s in (True, False)}
        self.assertEqual(len(paths), 324)
        self.assertRaises(ValueError, acquire, Path("."), CONTROLS[0], STANDARD)
        self.assertRaises(ValueError, acquire, Path("."), CONTROLS[0], GRID[0], spot=True)

    def test_control_launch_is_never_an_input(self):
        case = CONTROLS[0]
        archive = {replace(case, policy=p.case.policy): replace(p, case=replace(case, policy=p.case.policy))
                   for p in (launch(None), launch(STANDARD))}

        def alternate(_folder, c, rule, program=None, spot=False):
            return replace(launch(rule), case=c)

        with patch("rule_replay.acquire", side_effect=alternate):
            prior, runs, _ = play(archive, [case], Path("."))
            after, repeated, spots = play(archive, [case], Path("."), check_spots=True)
        self.assertEqual((prior, runs), (after, repeated))
        self.assertEqual(len(spots), 1)
        self.assertEqual(spots[case].daily, after[case][SPOT][1])

        def mismatch(folder, c, rule, program=None, spot=False):
            if spot:
                return archive[case]
            return alternate(folder, c, rule)

        with patch("rule_replay.acquire", side_effect=mismatch):
            self.assertRaises(ValueError, play, archive, [case], Path("."), check_spots=True)
