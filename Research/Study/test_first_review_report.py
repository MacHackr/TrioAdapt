from copy import deepcopy
from dataclasses import replace
from unittest import TestCase

from first_review import analysis
from first_review_report import join, summarize
from metrics import Case
from necessity import Branch


class ReviewInputs(TestCase):
    def setUp(self):
        c = Case("combined", 3, 4101, "stable", "fixed")
        a = replace(c, scenario="up")
        b = replace(c, scenario="pulseUp")
        sources, prior, masks = [], {}, {}
        forks = [dict(scenario="pulseUp", policy=p, common_72h="common", decision_at_return=p, sensor=2)
                 for p in ("fixed", "standard")]
        for case in (a, b):
            masks[case] = [Branch(0, 0, 0, (0,)*25)]
            for p in ("fixed", "standard"):
                key = replace(case, policy=p)
                prior[key] = {"sha256": key.key}
                sources.append(dict(policy=p, scenario=case.scenario, sha256=key.key))
        self.witness = c, "up", "pulseUp", dict(sources=sources, forks=forks), masks, {a: {"s"}, b: {"s"}}, prior

    def test_require_matched_beginnings(self):
        cases, calendars, claim = join(*self.witness)
        self.assertEqual(len(cases), 2)
        self.assertEqual([len(x) for x in calendars], [32, 32])
        self.assertEqual(claim["firstAction"], "s")
        for field, value in (("common_72h", "other"), ("sensor", 0), ("sensor", 288),
                             ("decision_at_return", "")):
            altered = deepcopy(self.witness)
            altered[3]["forks"][1][field] = value
            with self.assertRaises(ValueError):
                join(*altered)
        for key in ("sources", "signs"):
            altered = deepcopy(self.witness)
            if key == "sources":
                altered[3][key][0]["sha256"] = "stranger"
            else:
                altered[5][cases[1]] = {"d"}
            with self.assertRaises(ValueError):
                join(*altered)

    def test_summary_does_not_hide_unreachable_cases(self):
        result = []
        a, b = [0]+[None]*31, [None, 1]+[None]*30
        for seed, x, y in ((1, a, b), (2, a, a), (3, a, [None]*32)):
            result.append(dict(subject=3, seed=seed, firstAction="+", **analysis(x, y, (1, 2))))
        summary = summarize(result)
        self.assertEqual((summary["profiles"], summary["pairs"], summary["firstActive"]), (1, 3, 3))
        self.assertEqual((summary["firstUnreachable"], summary["firstIncompatible"], summary["firstAttained"]),
                         (1, 1, 1))
        self.assertEqual((summary["knownFewer"], summary["firstFewer"]), (2, 1))
        self.assertIsNone(summarize(result[2:])["firstAdditional"])
        with self.assertRaises(ValueError):
            summarize(result+result)
