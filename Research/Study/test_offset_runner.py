from dataclasses import replace
from unittest import TestCase

from metrics import Case
from offset_runner import aligned, expected, first_action, initial


class OffsetRunnerTests(TestCase):
    def setUp(self):
        self.base = Case("regime", 401, 9301, "stable", "fixed")
        self.proof = dict(initial="same", review_prefix="same", stimuli="equal")

    def test_outcome_and_proof_order(self):
        self.assertEqual(len(expected()), 960)
        self.assertEqual(len(set(expected())), 960)
        self.assertEqual(len(expected(["memory"])), 120)
        raw = b"header\nfirst\nsecond\n"
        self.assertEqual(initial(raw, 1), initial(raw+b"third", 1))
        self.assertNotEqual(initial(raw, 1), initial(raw, 2))

    def test_time_and_task_pairing(self):
        other = replace(self.base, seed=9302)
        aligned({self.base: self.proof, other: dict(self.proof, initial="other", review_prefix="other")})
        self.assertRaises(ValueError, aligned, {self.base: self.proof, other: dict(self.proof, stimuli="other")})
        up = replace(self.base, scenario="up")
        aligned({self.base: self.proof, up: dict(self.proof, review_prefix="other", stimuli="different")})
        self.assertRaises(ValueError, aligned, {self.base: self.proof, up: dict(self.proof, initial="other")})
        reviewed = replace(self.base, policy="standard")
        self.assertRaises(ValueError, aligned, {self.base: self.proof, reviewed: dict(self.proof, review_prefix="other")})

    def test_first_meal_intervention(self):
        row = dict(cgm=105, plasma=102, review="none", reported=25, scale=1, meal=2.5)
        first_action([row], [dict(row)])
        first_action([row], [dict(row, meal=2.2)])
        self.assertRaises(ValueError, first_action, [row], [dict(row, meal=2.6)])
        self.assertRaises(ValueError, first_action, [row], [dict(row, meal=2.2, cgm=120)])
        self.assertRaises(ValueError, first_action, [row], [dict(row, cgm=120)])
        self.assertRaises(ValueError, first_action, [row], [])
