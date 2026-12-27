import unittest

from certainty import clock, prefixes
from certainty_tables import by_arm, compare, contrasts, paired, summary, totals
from metrics import Case, DAY, SCENARIOS


class Selection(unittest.TestCase):
    def setUp(self):
        self.open = clock(prefixes([2]*DAY, False))
        self.locked = clock(prefixes([2]*DAY, True))
        self.up = clock(prefixes([3]*73+[2]*215, False))
        self.down = clock(prefixes([0]*3+[2]*285, False))
        self.empty = clock(prefixes([3]*72+[2]*216, False))
        self.base = dict(stimuli="same", edits=2, tir=75, tbr70=0, tbr54=0,
                         coverage=100, plasma_coverage=100, rescues=1,
                         plasma_tir=75, plasma_tbr70=0, plasma_tbr54=0)
        self.old = (self.base, (self.open, self.down, self.locked, self.up, self.locked))
        self.new = (dict(self.base, edits=0), (self.open,)*5)

    def test_deadlines(self):
        v = totals(self.old[1], 60)
        self.assertEqual((v["offers"], v["edits"], v["certainDown"], v["certainUp"]), (3, 2, 1, 0))
        v = totals(self.old[1], 10)
        self.assertEqual((v["offers"], v["certain"], v["locked"]), (2, 2, 2))
        v = totals([self.empty], 10)
        self.assertEqual((v["offers"], v["empty"], v["certain"]), (1, 1, 0))
        self.assertEqual(totals([self.empty], 0)["offers"], 0)

    def test_decomposition(self):
        exact = paired(self.new, self.old, 10)
        self.assertEqual((exact["totalDelta"], exact["timingDelta"], exact["sameRuleDelta"]), (-5, -3, -2))
        self.assertEqual((exact["both"], exact["withCGM"], exact["withGuard"]), (1, 1, 1))
        long_lead = paired(self.new, self.old, 60)
        self.assertEqual((long_lead["totalDelta"], long_lead["sameRuleDelta"]), (0, 2))
        self.assertEqual((long_lead["both"], long_lead["withGuard"]), (0, 0))
        fewer = paired((self.new[0], (self.empty,)*5), self.old, 10)
        self.assertEqual((fewer["fewerEdits"], fewer["fewer"], fewer["both"]), (1, 0, 0))

    def test_one_interval(self):
        entry, t = self.new
        hurt = paired(({**entry, "tbr54": 100/(6*DAY)}, t), self.old, 10)
        self.assertEqual((hurt["both"], hurt["withCGM"], hurt["withGuard"]), (1, 0, 0))
        rescue = paired(({**entry, "rescues": 2}, t), self.old, 10)
        self.assertEqual((rescue["both"], rescue["withCGM"], rescue["withGuard"]), (1, 1, 0))
        with self.assertRaises(ValueError):
            paired(({**entry, "stimuli": "different"}, t), self.old, 10)
        with self.assertRaises(ValueError):
            paired(({**entry, "edits": 1}, t), self.old, 10)
        with self.assertRaises(ValueError):
            summary([dict(hurt, totalDelta=0)])

    def test_pairing(self):
        data = {Case(a, 301, 9201, s, "standard"): self.old if a == "combined" else self.new
                for a in ("combined", "memory", "regime", "regimeMemory") for s in SCENARIOS}
        domains, times = by_arm("coordination", data)
        self.assertEqual(len(domains), 4*6*9)
        self.assertEqual(sum(r["observations"] for r in times if r["scenario"] == "all"), 100)
        groups, pairs = compare("coordination", "controllers", data)
        self.assertEqual((len(groups), len(pairs)), (3*6*9, 15))
        self.assertTrue(all(r["withGuard"] for r in pairs))
        self.assertEqual(len(contrasts("primary", "dynamic")), 12)
        with self.assertRaises(ValueError):
            contrasts("offset", "dynamic")
