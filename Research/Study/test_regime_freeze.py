from itertools import product
from unittest import TestCase

from metrics import LENGTH
from regime_feedback import CELLS, histories
from regime_freeze import NAMES, receipts, swift
from regime_verify import variants


def rows(group, idx):
    for (s, seed), (meal, review), (arm, level) in product(histories(group), CELLS, variants(group, idx)):
        values = (s, seed, arm, level, meal, review, "0"*64, "1"*64, "a"*64, "" if arm == "control" else "1e-14")
        yield dict(zip(NAMES, map(str, values), strict=True))


class InterventionSelectionTests(TestCase):
    def test_whole_histories_only(self):
        for group, n in (("search", 3072), ("test", 6144)):
            data = list(rows(group, 19))
            self.assertEqual(receipts(data, group, 19), {"trials": n, "steps": n*LENGTH, "max_error": 1e-14})
            self.assertRaises(ValueError, receipts, data[:-1], group, 19)
            self.assertRaises(ValueError, receipts, data, group, 18)
            self.assertRaises(ValueError, receipts, data+data[:1], group, 19)

    def test_corruption(self):
        data = list(rows("search", 2))
        for key, value in (("error", "nan"), ("error", "0.001"), ("error", "-1e-16"), ("index", "5"),
                           ("sha256", "z"*64), ("stimuli", "2"*64), ("before_review", "b"*64)):
            changed = [data[0], {**data[1], key: value}, *data[2:]]
            self.assertRaises(ValueError, receipts, changed, "search", 2)
        data[0].update(error="0")
        self.assertRaises(ValueError, receipts, data, "search", 2)

    def test_only_one_choice(self):
        self.assertRaises(ValueError, swift, 36)
        self.assertRaises(ValueError, swift, -1)
        self.assertIn(b"selectedIndex = 0\n", swift(0))
        self.assertEqual(len({swift(i) for i in range(36)}), 36)
