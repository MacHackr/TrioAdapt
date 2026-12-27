from unittest import TestCase

from metrics import DAY, LENGTH
from regime_check import check_pump, meal_levels, review, split, transfer
from regime_episodes import episode, post_window
from regime_feedback import CELLS, parameters
from regime_verify import matched, variants
from prefix import HEADER


class RegimeAuditTests(TestCase):
    def test_virtual_receipts_and_expiry(self):
        p = {"hourly": 1.15, "gramsPerUnit": 9}
        row = dict(rate=.25, minutes="30", temp="0.25", micro=0., reported=36., meal=3.)
        self.assertRaises(ValueError, check_pump, row, p, None, False)
        active, smaller = check_pump(row, p, None, True)
        self.assertTrue(smaller)
        self.assertEqual(active, (.25, 5))
        after = dict(rate=.25, minutes="", temp="", micro=0., reported=0., meal=0.)
        for _ in range(5):
            active, _ = check_pump(after, p, active, True)
        self.assertIsNone(active)
        self.assertRaises(ValueError, check_pump, after, p, None, True)
        self.assertRaises(ValueError, check_pump, {**row, "micro": .1}, p, None, True)
        self.assertEqual(check_pump({**after, "rate": 1.15}, p, None, False), (None, False))
        self.assertEqual(meal_levels(50, 5), [10., 8.75, 7.5, 6.25])

    def test_strict_boundaries(self):
        self.assertEqual(review([220]*259, 10, 4), ("inadequate", 10))
        self.assertEqual(review([220]*260, 10, 4), ("up", 11))
        self.assertEqual(review([210]*72+[90]*216, 10, 2), ("stable", 10))
        self.assertEqual(review([53]*3+[90]*285, 10, 2), ("down", 9))
        self.assertEqual(review([53]*3+[90]*285, 10, 1), ("blocked", 10))
        self.assertEqual(review([53]*3+[90]*285, 7, 2), ("limit", 7))
        self.assertEqual(review([69]*12+[210]*276, 10, 2), ("down", 9))

    def test_guardrails_and_relative_edits(self):
        self.assertEqual(transfer(1.2, 0, .35, .02, 0, 77, parameters(5)), 1.)
        self.assertEqual(transfer(1., 0, .35, .02, 0, 93, parameters(5)), 1.)
        self.assertEqual(transfer(1., 0, .35, .02, 0, 94, parameters(5)), 1.055)
        self.assertEqual(transfer(1., .30, -.15, 0, .15, 111, parameters(34)), 1.)
        self.assertEqual(transfer(1., 0, -.35, 0, 0, 50, parameters(35)), .92)

    def test_pulse_windows_are_half_open(self):
        d = dict(shape="separated", signal="drift", onset=241, duration=121, separation=98, change=320)
        self.assertEqual(post_window(d), (362, 460))
        self.assertEqual(post_window(dict(d, shape="pulse")), (362, 362+DAY))
        self.assertEqual(post_window(dict(d, shape="stable")), (0, 0))
        summary = dict(arm="control", index=-1, subject=1, seed=10640, meal="memory", review="fixed")
        rows = [dict(factor=1., cgm=90, plasma=92., rescue=0, review="none") for _ in range(LENGTH)]
        for t in (361, 362, 459, 460):
            rows[t].update(cgm=53, plasma=68., rescue=15, review="up")
        rows[363]["cgm"] = None
        result = episode(rows, d, summary)
        self.assertEqual(result["observed"], 97)
        self.assertEqual(result["plasma"], 98)
        self.assertEqual(result["postRescues"], 2)
        self.assertEqual(result["postEdits"], 2)
        self.assertEqual(result["sensorVeryLow"], 2)
        self.assertEqual(result["plasmaVeryLow"], 0)
        self.assertIsNone(result["response_h"])
        self.assertIsNotNone(result["return_h"])
        edited = episode(rows, d, {**summary, "review": "standard"})
        self.assertIsNone(edited["return_h"])

    def test_paired_worlds(self):
        self.assertRaises(ValueError, split, HEADER*3)
        self.assertRaises(ValueError, split, b"x"+HEADER*4)
        self.assertEqual(split(HEADER*4), [HEADER]*4)
        arms = variants("test", 15)
        self.assertEqual(arms[:2], variants("search", 15))
        bundle = {v: [(v, dict(meal=m, review=r, stimuli="same", before_review=m), None)
                      for m, r in CELLS] for v in arms}
        levels = [[1, 2]]*4
        aligned = matched(bundle, levels)
        self.assertEqual([row[0] for row in aligned], list(arms)*4)
        self.assertRaises(ValueError, matched, bundle, levels[:-1])
        bundle[arms[0]][1][1]["before_review"] = "changed"
        self.assertRaises(ValueError, matched, bundle, levels)
        bundle[arms[0]][1][1].update(before_review="common", stimuli="changed")
        self.assertRaises(ValueError, matched, bundle, levels)
