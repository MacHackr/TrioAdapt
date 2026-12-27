from dataclasses import replace
from unittest import TestCase

from campaign import cases
from metrics import Case, DAY, LENGTH, START
from regime_reference import NEW, PLANS, command, inspect, next_edit, ordered, profiles, recovery


class RegimeReferenceTests(TestCase):
    def setUp(self):
        self.case = Case("regime", 3, 4101, "pulseDown", "standard")
        self.profiles = [dict(tenths=i, scale=i/10, hourly=1., sensitivity=40., gramsPerUnit=10.)
                         for i in range(7, 14)]
        self.doc = dict(plan="primary", subject=3, seed=4101, scenario="pulseDown", policy="standard",
                        option="nominal", response=17, filter=31, meal=5, arms=list(ordered("primary")),
                        profiles=self.profiles)
        self.data = [dict(rate=1., temp="", minutes="", micro=0., reported=0., meal=0., cgm=120,
                          scale=1., rescue=0., review="none", plasma=120.) for _ in range(LENGTH)]

    def test_matrix_sizes(self):
        self.assertEqual(sum(len(cases(p, ordered(p)[:-2])) for p in PLANS), 1952)
        self.assertEqual(sum(len(cases(p, NEW)) for p in PLANS), 2112)
        self.assertRaises(ValueError, ordered, "cadence")
        self.assertEqual(command("executable", self.case),
                         ["executable", "regime-reference", "3", "4101", "pulseDown", "standard", "nominal"])

    def test_profile_grid(self):
        p = profiles(dict(self.doc), "primary", self.case, 17)
        self.assertEqual(p[10]["scale"], 1.)
        self.assertRaises(ValueError, profiles, dict(self.doc), "primary", self.case, 18)
        for key, value in (("subject", 4), ("meal", 6), ("option", "noRescue"), ("arms", ["combined"])):
            self.assertRaises(ValueError, profiles, {**self.doc, key: value}, "primary", self.case, 17)
        self.profiles[-1]["scale"] = 1.2
        self.assertRaises(ValueError, profiles, dict(self.doc), "primary", self.case, 17)

    def test_strict_and_lenient_proxies(self):
        low = [65]*8 + [120]*280
        high = [185]*78 + [120]*210
        self.assertEqual(next_edit(low, "strict", 2*DAY, 10), ("down", 9))
        self.assertEqual(next_edit(low, "standard", 2*DAY, 10), ("stable", 10))
        self.assertEqual(next_edit(high, "standard", 2*DAY, 10), ("up", 11))
        self.assertEqual(next_edit(high, "lenient", 2*DAY, 10), ("stable", 10))
        self.assertEqual(next_edit(high, "strict", 2*DAY-1, 10), ("blocked", 10))
        self.assertEqual(next_edit([None]*29+low[:259], "strict", 2*DAY, 10), ("inadequate", 10))
        self.assertEqual(next_edit([51]*3+[100]*285, "lenient", 2*DAY, 10), ("down", 9))

    def test_previous_day_and_actual_intervention(self):
        p = profiles(dict(self.doc), "primary", self.case, 17)
        for item in self.data[START:START+80]:
            item.update(cgm=190)
        for item in self.data[START+DAY:]:
            item.update(scale=1.1)
        for t in range(START+DAY, LENGTH, DAY):
            self.data[t]["review"] = "up" if t == START+DAY else "stable"
        levels, actions = inspect(self.case, self.data, p)
        self.assertEqual(actions, 0)
        self.assertEqual(levels[START+DAY-1]["scale"], 1.0)
        self.assertEqual(levels[START+DAY]["scale"], 1.1)
        self.data[START+DAY]["review"] = "blocked"
        self.assertRaises(ValueError, inspect, self.case, self.data, p)

    def test_rescue_clock(self):
        p = profiles(dict(self.doc), "primary", self.case, 17)
        fixed = replace(self.case, policy="fixed")
        disabled = replace(fixed, option="noRescue")
        for r in self.data[:9]:
            r["cgm"] = 60
        inspect(disabled, self.data, p)
        self.assertRaises(ValueError, inspect, fixed, self.data, p)
        self.data[1]["rescue"] = self.data[7]["rescue"] = 15
        inspect(fixed, self.data, p)
        self.assertRaises(ValueError, inspect, disabled, self.data, p)

    def test_after_hours_not_after_calendar_day(self):
        for t in (647, 648, 863, 864, 935, 936, 1151, 1152):
            self.data[t].update(cgm=51, plasma=68)
        brief = recovery(replace(self.case, scenario="briefUp"), self.data)
        self.assertEqual(brief["start"], 648)
        self.assertEqual(brief["sensorVeryLow"], 4)
        pulse = recovery(self.case, self.data)
        self.assertEqual(pulse["start"], 864)
        self.assertEqual(pulse["plasmaLow"], 4)
        self.assertEqual(pulse["plasmaVeryLow"], 0)
        self.assertRaises(ValueError, recovery, replace(self.case, scenario="up"), self.data)
