from fractions import Fraction
from unittest import TestCase

from regime_feedback import (ARMS, CELLS, ENDPOINTS, FIELDS, GROUPS, SIZE, differences, histories,
                             parameters, risks, validate_row)


class RegimeFeedbackTests(TestCase):
    def setUp(self):
        self.row = dict(subject=1, seed=10576, arm="control", index=-1, meal="common", review="fixed",
                        observed=1800, sensorIn=1501, sensorLow=42, sensorVeryLow=3, plasmaIn=1639,
                        plasmaLow=13, plasmaVeryLow=2, rescues=3, edits=0, blocked=0,
                        minSensor=49, minNadir=52.3, reductions=0)
        self.zero = {g: {k: Fraction() for k in ENDPOINTS} for g in GROUPS}

    def test_cells(self):
        self.assertEqual(len(histories("search"))*len(CELLS)*len(ARMS), 56832)
        self.assertEqual(len(histories("test"))*len(CELLS)*4, 6144)
        self.assertEqual(len(set(histories("test")) & set(histories("search"))), 0)
        self.assertEqual(len({tuple(parameters(i).values()) for i in range(36)}), 36)
        self.assertEqual(parameters(35), dict(baseline=1., caution=.35, rise=1.22, fall=1.14))
        self.assertRaises(ValueError, parameters, -1)

    def test_raw_denominators(self):
        r = self.row
        new = {**r, "arm": "joint", "index": 10, "sensorLow": 43, "plasmaVeryLow": 1}
        diff = differences(new, r)
        self.assertEqual(diff["sensorLow"], Fraction(1, 18))
        self.assertEqual(diff["plasmaVeryLow"], Fraction(-100, SIZE))
        for field in ("observed", "review", "meal", "subject", "seed"):
            self.assertRaises(ValueError, differences, {**new, field: None}, r)
        self.assertRaises(ValueError, differences, r, new)

    def test_schema(self):
        r = self.row
        fields = tuple(r[k] for k in FIELDS[:6])
        validate_row(r, fields)
        for key, value in (("subject", 8), ("observed", SIZE+1), ("sensorLow", 1), ("blocked", 1),
                           ("reductions", 1), ("edits", 1), ("minNadir", float("nan")), ("minSensor", 60)):
            self.assertRaises(ValueError, validate_row, {**r, key: value}, fields)

    def test_priorities_all_eight_groups_and_both_chains(self):
        self.assertEqual(risks(self.zero), (0, 0, 0, 0, 0))
        group = self.zero[("simglucose", "common", "standard")]
        group.update(sensorLow=Fraction(1, 3), plasmaVeryLow=Fraction(1, 4), rescues=Fraction(3, 10),
                     edits=Fraction(-1, 4))
        self.zero[("hovorka", "memory", "fixed")]["sensorIn"] = Fraction(-2)
        p, r, a, m, s = risks(self.zero)
        self.assertEqual((p, r, a), (Fraction(5, 2), Fraction(3, 10), 0))
        self.assertEqual(m, Fraction(-1, 16))
        self.assertEqual(s, Fraction(11, 32))
        self.zero.pop(("hovorka", "memory", "fixed"))
        self.assertRaises(ValueError, risks, self.zero)
