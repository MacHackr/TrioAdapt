from dataclasses import replace
from fractions import Fraction
import unittest

from deferral_analysis import tabulate
from deferral_archive import archive
from deferral_effects import (GLUCOSE, METRICS, changed, effect, events, harms, passes, profile, summarize)
from metrics import Case, SCENARIOS


class Reports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pilots, _ = archive("pilot")

    @staticmethod
    def fixture(pair, skip):
        active = sum((x != "0") << i for i, x in enumerate(pair.daily["directions"]))
        bound = dict(pair.daily, offered=active, policy="bound")
        return replace(pair, bound=bound, learned=dict(pair.first if skip else bound, policy="learned"))

    def test_new_and_displaced(self):
        self.assertEqual(changed("+-d--", "-+--d"), (2, 2))
        self.assertEqual(changed("+----", "d----"), (1, 1))
        self.assertEqual(changed("ssbsi", "-----"), (0, 0))
        with self.assertRaises(ValueError):
            changed("d", "--")
        p = self.pilots[0]
        before = dict(p.daily, actual="+-d--", edits=2, opportunity=1)
        p = replace(p, daily=before, y=-100)
        after = dict(p.first, actual="-+--d", edits=2, deferred=1)
        flags = events(p, after)
        self.assertEqual((flags["laterNew"], flags["laterMissing"], flags["laterUp"]), (2, 1, 1))
        self.assertEqual(flags["withheld"], 1)
        with self.assertRaises(ValueError):
            events(p, dict(after, edits=1))

    def test_deterioration_never_rounded_away(self):
        means = {k: 0 for k in METRICS}
        self.assertFalse(passes(means))
        self.assertTrue(passes(dict(means, edits=-1)))
        for k in (*GLUCOSE, "rescues"):
            d = dict(means, edits=-1)
            d[k] = Fraction(-1 if k.endswith("tir") else 1, 10**12)
            self.assertEqual(harms(d), [k])
            self.assertFalse(passes(d))

    def test_pilot_witnesses(self):
        seen = 0
        for p in self.pilots:
            for skip in (True, False):
                trial = self.fixture(p, skip)
                choice = effect(trial, "decision")
                total = effect(trial, "total")
                reach = effect(trial, "reach")
                for k in METRICS[:-1]:
                    self.assertEqual(choice.diff[k], total.diff[k])
                    self.assertEqual(reach.diff[k], 0)
                self.assertEqual(choice.diff["offers"]+reach.diff["offers"], total.diff["offers"])
                self.assertEqual(choice.flags["withheld"], int(skip and p.impending))
                seen += choice.flags["withheld"]
                self.assertEqual(choice.flags["deferred"], int(choice.tomorrow is not None))
        self.assertGreater(seen, 0)

    def test_all_conditions_and_synthetic_comparator(self):
        # Shape-only fixtures use the program pilots. No control trajectory or reserved outcome is read.
        pairs = []
        references = {}
        for seed in (9301, 9302):
            for i, shape in enumerate(SCENARIOS):
                p = self.fixture(self.pilots[i], True)
                p = replace(p, controller="combined", task=replace(
                    p.task, group="offset", subject=401, scenario=shape, seed=seed))
                pairs.append(p)
                row = profile(p.daily)
                c = Case("trio", 401, seed, shape, "standard")
                references[c] = dict(coverage=100, reviews_stable=5, stimuli=p.daily["stimuli"],
                                     sha256="0"*64, **{k: float(v) for k, v in row.items()})
        cases, cells, people = tabulate("offset", pairs)
        self.assertEqual((len(cases), len(cells), len(people)), (40, 72, 18))
        direct, different, _ = tabulate("offset", pairs, references)
        self.assertEqual((len(direct), len(different)), (10, 18))
        self.assertNotIn("laterNew", direct[0])
        self.assertEqual(different[0]["delta_tir"], cells[18]["delta_tir"])
        with self.assertRaises(ValueError):
            tabulate("test", pairs, references)
        with self.assertRaises(ValueError):
            summarize([], {})
        with self.assertRaises(ValueError):
            summarize([effect(pairs[0], "decision")]*2, {})
        references[c]["stimuli"] = "changed"
        with self.assertRaises(ValueError):
            effect(pairs[-1], "system", references)


if __name__ == "__main__":
    unittest.main()
