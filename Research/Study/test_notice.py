from copy import deepcopy
from unittest import TestCase

from notice import (CALIBRATION, PILOTS, TRAIN, DIRECTIONS, CONTROLLERS, NAMES, design,
                    features, insufficient, review, verify)


class NoticeTests(TestCase):
    def test_feature_clock_thresholds_missingness_and_scope(self):
        tail = [39, 53, 54, 69, 70, 84, 85, 160, 161, 180, 181, 251]
        expected = (12, 2, 4, 6, 4, 2, 1, sum(tail), 39, 251, 251)
        self.assertEqual(features([None] * 204 + tail), expected * 4)
        self.assertEqual(len(set(NAMES)), 44)
        staggered = [100] * 204 + [None] * 12
        self.assertEqual(features(staggered)[:11], (0,) * 11)
        self.assertEqual(features(staggered)[11], 24)
        self.assertTrue(insufficient([None] * 22 + [100] * 194, 216))
        self.assertFalse(insufficient([None] * 21 + [100] * 195, 216))
        for bad in ([100] * 288, [100] * 215, [True] * 216, [401] * 216, [38] * 216):
            self.assertRaises(ValueError, features, bad)

    def test_label_cutoffs_lock_and_coverage(self):
        def event(items, locked=False, tenths=10):
            return review(items + [100] * (288-len(items)), locked, tenths)
        self.assertEqual(event([69] * 11), "stable")
        self.assertEqual(event([69] * 12), "down")
        self.assertEqual(event([53] * 2), "stable")
        self.assertEqual(event([53] * 3 + [181] * 90), "down")
        self.assertEqual(event([181] * 72), "stable")
        self.assertEqual(event([181] * 73 + [60] * 2), "up")
        self.assertEqual(event([181] * 73 + [60] * 3), "stable")
        self.assertEqual(event([181] * 73, True), "blocked")
        self.assertEqual(event([181] * 73, False, 13), "limit")
        self.assertEqual(event([53] * 3, False, 7), "limit")
        self.assertEqual(event([None] * 29), "inadequate")
        self.assertEqual(event([None] * 28), "stable")

    def test_matrix_has_no_evaluation_case_or_shared_key(self):
        rows = design()
        self.assertEqual(len(rows), len(set(rows)))
        self.assertEqual(len(rows), 2520)
        self.assertTrue(set(PILOTS).isdisjoint(rows))
        self.assertTrue(set(CALIBRATION).isdisjoint(TRAIN))
        self.assertEqual({row[0] for row in rows}, {1, 2, 901, 902, 903, 904})
        self.assertEqual(sum(r[1] in TRAIN for r in rows), 1512)

    def test_reconstruct_both_arms_without_future_observations(self):
        key = (901, 9069, "down")
        tape = [100] * 216 + [50] * 72
        pair = dict(subject=key[0], seed=key[1], scenario=key[2])
        for controller in CONTROLLERS:
            pair[controller] = [dict(readings=tape, features=features(tape[:216]), insufficient=False,
                                     event="blocked" if day % 2 else "down", locked=bool(day % 2))
                                for day in range(5)]
        rows = verify(pair, key)
        self.assertEqual(sum(x.event in DIRECTIONS for x in rows), 6)
        for controller in CONTROLLERS:
            for field, value in (("locked", 0), ("insufficient", True), ("features", (0,) * 44),
                                 ("readings", [100] * 288), ("event", "up")):
                changed = deepcopy(pair)
                changed[controller][0][field] = value
                self.assertRaises(ValueError, verify, changed, key)
        self.assertRaises(ValueError, verify, pair, (901, 9067, "down"))
