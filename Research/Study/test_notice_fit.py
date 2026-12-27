from dataclasses import replace
from unittest import TestCase

from notice import Example, WIDTH, DIRECTIONS, features
from notice_fit import describe, fit, swift
from notice_model import bound, rank


class NoticeFitTests(TestCase):
    def setUp(self):
        self.rows = []
        for seed in range(9070, 9088):
            for event, value in (("up", 230), ("down", 50), ("stable", 100)):
                self.rows.append(Example(1, seed, "stable", "memory", 1, False, False, event,
                                         features([value]*216)))

    def test_logistic_rank_and_eligible_partition(self):
        for direction in DIRECTIONS:
            model, diagnostics = fit(self.rows, direction)
            self.assertEqual(len(model["weights"]), WIDTH)
            self.assertEqual(diagnostics["positives"], 18)
            self.assertEqual(bound(model), diagnostics["worst_int64_bound"])
            first = sorted(self.rows, key=lambda x: -rank(model, x.vector))[:18]
            self.assertTrue(all(x.event == direction for x in first))
            for bad in (dict(locked=True), dict(insufficient=True), dict(seed=9088)):
                changed = [replace(self.rows[0], **bad)] + self.rows[1:]
                self.assertRaises(ValueError, fit, changed, direction)

    def test_nil_threshold_is_an_invitation_when_unlocked(self):
        model = dict(intercept=-1, weights=[0]*WIDTH, threshold=None)
        models = dict.fromkeys(DIRECTIONS, model)
        self.assertEqual(swift(models).count(b"threshold: nil"), 2)
        stats = describe(self.rows, models)
        self.assertEqual(stats["total"], 54)
        self.assertEqual(stats["invited"], 54)
        self.assertEqual(stats["without_edit"], 18)
        self.assertEqual(stats["missed_up"] + stats["missed_down"], 0)
