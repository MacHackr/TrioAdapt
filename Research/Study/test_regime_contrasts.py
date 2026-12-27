from dataclasses import replace
from fractions import Fraction
from unittest import TestCase

from inference import Pair
from metrics import Case, DAY, START
from regime_contrasts import check_period, contrasts, event_value, losses
from regime_reference import PLANS


class RegimeContrastTests(TestCase):
    def setUp(self):
        self.case = Case("regime", 3, 4101, "pulseUp", "fixed")
        self.base = dict(start=START+DAY, sensorN=288, plasmaN=288, rescues=1, edits=0, sensorIn=245,
                         sensorLow=10, sensorVeryLow=3, plasmaIn=248, plasmaLow=12, plasmaVeryLow=1)
        self.source = dict(rescues=1, edits=0, coverage=100., d2_tir=100*245/288, d2_tbr70=100*10/288,
                           d2_tbr54=100*3/288)

    def test_denominators(self):
        self.assertEqual(event_value(self.base, "tir"), Fraction(100*245, 288))
        self.assertEqual(event_value(self.base, "plasma_tbr70"), Fraction(100*12, 288))
        self.assertEqual(event_value(self.base, "rescues"), 1)
        check_period(self.case, self.base, self.source)
        for k, v in (("sensorIn", 244), ("sensorLow", 39), ("sensorVeryLow", 11), ("plasmaLow", 41),
                     ("plasmaN", 280), ("rescues", 2), ("edits", -1), ("start", START)):
            self.assertRaises(ValueError, check_period, self.case, {**self.base, k: v}, self.source)
        brief = replace(self.case, scenario="briefUp")
        self.assertRaises(ValueError, check_period, brief, self.base, self.source)
        check_period(brief, dict(self.base, start=START+72, sensorIn=230), self.source)

    def test_aggregate_losses(self):
        cases = [Pair(3, 4102, dict(self.base, plasmaIn=246, sensorLow=11), self.base),
                 Pair(4, 4101, self.base, self.base),
                 Pair(4, 4102, dict(self.base, sensorIn=244, sensorLow=11, plasmaVeryLow=2), self.base)]
        check = losses(cases, event_value)
        self.assertEqual(check["any_worse"], 2)
        self.assertEqual(check["plasma_tbr54_worse"], 1)
        self.assertEqual(check["tbr70_worse"], 2)
        self.assertEqual(check["listed"], "003/4102 004/4102")

    def test_original_is_separate(self):
        for plan in PLANS:
            self.assertEqual(contrasts(plan, True), [("regime", "trio"), ("regimeMemory", "trio")])
            self.assertFalse(any(right == "trio" for _, right in contrasts(plan, False)))
            self.assertEqual(("regimeMemory", "memory") in contrasts(plan, False), plan not in ("model", "settings"))
