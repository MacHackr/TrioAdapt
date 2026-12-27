"""Tests for the independent, cohort-level TA-17 checks, without research data."""
import csv
from fractions import Fraction
from io import StringIO
import unittest

from actuation_analysis import group_data, outcomes
from actuation_tables import Difference
import actuation_verify as second
from fork_runner import table
from metrics import Case, DAY
from paired_runner import methods
from paired_time import EVENTS, PULSES
from prefix import sha
from test_actuation import fake_case


def worlds(arms, numbers=((3,4101),(3,4102),(4,4101),(4,4102))):
    rows = {}
    for i, arm in enumerate(arms):
        for profile, seed in numbers:
            c = Case(arm, profile, seed, "stable", "fixed")
            values, factors, sensor, sensor_blocks = {}, [], [], []
            for s in EVENTS:
                sign = 1 if s in ("up","pulseUp") else -1
                pulse = s in PULSES
                t = 288-i if seed % 2 else None
                factors.append(dict(scenario=s,twin_response=t,twin_return=289 if pulse else None))
                sensor.append(dict(scenario=s,level="cgm",limit=10,begin=DAY if pulse else 0,
                                   permanent=t,by24=int(t is not None)))
                first = Difference(sign,-sign,sign, 8+i)
                values[s] = [first, Difference(0,0,0,1), first, Difference(sign,0,0,10), first, first]
                for n in range(24):
                    sensor_blocks.append(dict(scenario=s,begin=n*72,end=n*72+72,cgm_inside=62,
                        cgm_below70=2,cgm_below54=0,rescues=0,stable_cgm_inside=64,
                        stable_cgm_below70=1,stable_cgm_below54=0,stable_rescues=1))
            rows[c] = values, dict(sources=[{"invariant":"a"*64}],factors=factors,distances=sensor,blocks=sensor_blocks)
    return rows


def encode(rows):
    return list(csv.DictReader(StringIO(table(rows).decode())))


def secondary(records):
    return {(s,i):tuple(Fraction(getattr(x,k), x.denominator) for k in second.CHANNELS)
            for s, days in records.items() for i,x in enumerate(days,1)}


class ReportTests(unittest.TestCase):
    def test_independent_pipeline(self):
        plan = "primary"
        fields = worlds([*methods(plan,"controllers"),"trio"])
        computed = outcomes(plan,"trio",group_data(plan,fields))
        self.assertEqual(len(computed["contributions"]),144)
        self.assertEqual(len(computed["summary"]),4)
        pulse = [row for row in computed["summary"] if row["scenario"] == "pulseUp"]
        records = [second.timing(secondary(v),g,"pulseUp") for c,(v,g) in fields.items() if c.arm == "trio"]
        head = dict(cohort=plan,arm="trio",scenario="pulseUp",phase="return",profiles=2)
        expected = [dict(**head,**second.frequency(records,True))]
        second.compare_rows(encode(pulse),expected,"pulse")
        for key in ("unresolved","initial_f1a0","f0a1g1","first_n","after_hit_amount"):
            changed = [dict(pulse[0], **{key:9})]
            with self.assertRaises(ValueError):
                second.compare_rows(encode(changed),expected,"pulse")
        daily = [r for r in computed["daily"] if r["scenario"] == "pulseDown" and r["day"] == 2]
        dates = [second.day_data(secondary(v),g,"pulseDown",2) for c,(v,g) in fields.items() if c.arm == "trio"]
        other = dict(cohort=plan, arm="trio", scenario="pulseDown", day=2, phase="return", elapsed=1)
        second.compare_rows(encode(daily),[dict(**other,**second.daysummary(dates))],"day")

    def test_strata(self):
        fields = worlds(methods("offset","controllers"), ((401,9301),(401,9302),(402,9301),(402,9302)))
        aggregate = group_data("offset",fields)
        results = outcomes("offset","controllers",aggregate)
        self.assertEqual(len(results["summary"]),72)
        self.assertEqual(len(results["profiles"]),144)
        for row in results["summary"]:
            self.assertEqual(row["profiles"],2)
            self.assertEqual(row["n"],4 if row["cohort"] == "offset" else 2)

    def test_mismatch_and_diverging_pulse(self):
        records = worlds(["adaptive","reference"])
        first = next(iter(records))
        days, group = records[first]
        group["sources"][0]["invariant"] = "b"*64
        with self.assertRaisesRegex(ValueError,"stimuli"):
            group_data("primary",records)
        group["sources"][0]["invariant"] = "a"*64
        group["factors"][2]["twin_response"] = None
        with self.assertRaisesRegex(ValueError,"first-day"):
            group_data("primary",records)
        group["factors"][2]["twin_response"] = DAY
        days["pulseUp"][0] = Difference(1,0,0,1)
        with self.assertRaisesRegex(ValueError,"first-day"):
            group_data("primary",records)

    def test_second_totals(self):
        _,data,source,_ = fake_case()
        self.assertEqual(second.alternate_totals(data,source["sha256"]).tolist(),[[24*DAY,12*DAY,24*DAY]]*6)
        with self.assertRaisesRegex(ValueError,"Changed"):
            second.alternate_totals(data,b"x")
        for line in (b",0.6,0.01,0,0.06\n", b",0,0,0,5\n", b",0,0,0,nan\n"):
            _,replaced,_,_ = fake_case(line)
            with self.assertRaises(ValueError):
                second.alternate_totals(replaced,sha(replaced))


if __name__ == "__main__":
    unittest.main()
