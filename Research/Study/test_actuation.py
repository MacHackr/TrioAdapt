"""Synthetic edge cases for TA-17. No reading of the cohort outcomes in these tests."""
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import product
import unittest

from actuation_measure import (PERIOD, components, days, lattice,
                               read_pair, relative, save)
from actuation_tables import (Difference, clocks, daily, day_row, decode,
                              difference, series, summarize)
from metrics import Case, DAY, LENGTH, START
from paired_time import EVENTS
from prefix import HEADER, sha


def fake_case(tick=b",1.2,0.05,0.1,0.25\n", event="up"):
    case = Case("adapt", 3, 4101, event, "fixed")
    data = HEADER+b"".join(str(i).encode()+b",field"*17+tick for i in range(LENGTH))
    source = dict(policy="fixed", sha256=sha(data), stimuli="e"*64, scenario=event)
    original = dict(source, daily_total=DAY/4)
    return case, data, source, original


def example(event, response, back, close, **extra):
    return dict(factors=[dict(scenario=event, twin_response=response, twin_return=back)],
                distances=[dict(scenario=event, by24=close, level="cgm", limit=10,
                                begin=DAY if event.startswith("pulse") else 0)], **extra)


class ReceiptTests(unittest.TestCase):
    def test_new_directory_is_created_only_on_request(self):
        with TemporaryDirectory() as work:
            folder = Path(work)/"TA17"/"Measurements"
            with self.assertRaises(FileNotFoundError):
                save(folder, "new", {".csv":b"1,2\n"}, False)
            self.assertFalse(folder.exists())
            save(folder, "new", {".csv":b"1,2\n"}, True)
            save(folder, "new", {".csv":b"1,2\n"}, False)
            with self.assertRaises(ValueError):
                save(folder, "new", {".csv":b"1,3\n"}, True)
            self.assertEqual((folder/"new.csv").read_bytes(), b"1,2\n")

    def test_booked_components(self):
        self.assertEqual(components(b"...ignored,1.2,0.05,0.1,0.25"), ((24, 12, 24), .25))
        self.assertEqual(components(b"8,0,0,0,0"), ((0, 0, 0), 0.))
        for line in (b"10,0,0.05,0,0.051", b"4,0.6,0.01,0,0.06", b"0,0,-0.05,0,-0.05",
                     b"x,0,0,0,nan", b"x,0,0,0,1e-5", b"x,0,0,15.05,15.05"):
            with self.assertRaises(ValueError):
                components(line)

    def test_lattice(self):
        for bound in (60, 80, 300):
            for i in range(bound+1):
                self.assertEqual(lattice(i/20, bound), i)
            for x in (-1e-11, .049, .051, bound/20+1e-10, (bound+1)/20, float("nan"), float("inf")):
                with self.assertRaises(ValueError):
                    lattice(x, bound)

    def test_incomplete_or_changed_archive(self):
        _, data, source, orig = fake_case()
        values, _ = days(data, source, orig)
        self.assertEqual(values, [(DAY*24, DAY*12, DAY*24)]*6)
        for raw, ref, prev in ((data[:-1], source, orig), (data+b"\n", source, orig),
                               (data, source, dict(orig, daily_total=0)),
                               (data, source, dict(orig, stimuli="a"*64)),
                               (data, dict(source, policy="standard"), orig)):
            with self.assertRaises(ValueError):
                days(raw, ref, prev)

    def test_same_first_day_and_fork(self):
        prior, raw, sources = {}, {}, []
        for event in (*EVENTS, "stable"):
            case, data, record, original = fake_case(event=event)
            raw[case], prior[case] = data, original
            sources.append(record)
        group = dict(sources=sources)
        valid = read_pair(case, group, prior, raw.get)
        self.assertEqual(len(valid), 24)
        self.assertEqual(decode(case, valid)["up"], [Difference(0,0,0,1)]*6)
        other = replace(case, scenario="pulseDown")
        # Same quantities, same average and a different bit in the first-day record.
        delta = raw[other].replace(str(START).encode()+b",field", str(START).encode()+b",fielD", 1)
        raw[other] = delta
        next(r for r in sources if r["scenario"] == "pulseDown")["sha256"] = sha(delta)
        prior[other]["sha256"] = sha(delta)
        with self.assertRaisesRegex(ValueError, "first 24 hours"):
            read_pair(case, group, prior, raw.get)

    def test_difference_keeps_signed_cancellation(self):
        a = Difference(**relative([25, 30, 45], [50, 25, 25]))
        self.assertEqual(a, Difference(-5, 1, 4, 20))
        self.assertEqual(a.ratios(), dict(total=0, rate=-25, micro=5, meal=20))
        for x in ((0,0,0), (1.,1,1), (10,-2,0), (4,3)):
            with self.assertRaises(ValueError):
                relative((1,1,1), x)
        for args in ((1,1,1,0), (0,0,0,2), (4,-8,-3,10), (-5,0,0,4), (True,0,0,1)):
            with self.assertRaises(ValueError):
                Difference(*args)

    def test_exact_limits(self):
        for s in EVENTS:
            sign = 1 if s in ("up", "pulseUp") else -1
            self.assertTrue(Difference(sign,0,0,8).met(s))
            self.assertFalse(Difference(sign,0,0,9).met(s))
            self.assertFalse(Difference(-sign,0,0,8).met(s))
            self.assertTrue(Difference(sign,0,0,10).close())
            self.assertFalse(Difference(sign,0,0,9).close())
        for base in range(1,35):
            for num in range(-base, base+1):
                d = Difference(**relative((base+num,0,0),(base,0,0)))
                self.assertEqual(d.met("up"), Fraction(num,base) >= Fraction(1,8))
                self.assertEqual(d.met("down"), Fraction(num,base) <= Fraction(-1,8))
                self.assertEqual(d.close(), abs(Fraction(num,base)) <= Fraction(1,10))

    def test_every_day_pattern(self):
        for width in (5,6):
            for mask in product((False,True), repeat=width):
                result = series(mask)
                hit = next((i+1 for i in range(width) if mask[i]), None)
                held = next((i+1 for i in range(width) if all(mask[i:])), None)
                self.assertEqual(result["first"], hit)
                self.assertEqual(result["permanent"], held)
                self.assertEqual(result["unresolved"], int(not mask[-1]))
                self.assertEqual(result["relapse"], int(any(mask[k] and not mask[k+1] for k in range(width-1))))
                for i in (1,2,3):
                    self.assertEqual(result[f"by{i}"], int(all(mask[i-1:])))
        for invalid in ([], [False, None], [1]):
            with self.assertRaises(ValueError):
                series(invalid)

    def test_pulse_proximity_is_unconditional(self):
        inside = Difference(1,0,0,10)
        miss = Difference(-1,0,0,5)
        rows = [clocks("pulseDown", [inside]*6, example("pulseDown", None, DAY, 1)),
                clocks("pulseDown", [miss, inside, miss, inside, inside, miss],
                       example("pulseDown", DAY, DAY+1, 0))]
        r = summarize(rows, True)
        self.assertEqual((r["n"], r["amount"], r["initial_amount"], r["after_hit_amount"]), (2,2,1,1))
        self.assertEqual((r["f1a1g1"], r["f0a1g0"], r["after_hit_relapse"], r["unresolved"]), (1,1,1,1))
        self.assertEqual(r["permanent_n"], 1)
        self.assertEqual(r["permanent_median_complete"], 1.)

    def test_sustained_does_not_use_pulse_return(self):
        values = [Difference(0,0,0,1)]*5+[Difference(1,0,0,8)]
        r = clocks("up", values, example("up",DAY+1,None,0))
        self.assertEqual((r["first"],r["permanent"],r["factor"],r["amount"]), (6,6,0,0))
        self.assertIsNone(summarize([r],False)["after_hit_amount"])
        with self.assertRaises(ValueError):
            clocks("up", values[1:], example("up",None,None,0))

    def test_day_uses_equal_weight_and_matching_control(self):
        counts = dict(cgm_inside=69,cgm_below70=2,cgm_below54=1,rescues=1,
                      stable_cgm_inside=70,stable_cgm_below70=1,stable_cgm_below54=0,stable_rescues=0)
        data = {"blocks":[dict(begin=i*72,end=i*72+72,scenario="pulseUp",**counts) for i in range(4,8)]}
        a, b = [day_row("pulseUp",2,d,data) for d in (Difference(1,0,0,2), Difference(1,-1,0,10))]
        m = daily([a,b])
        self.assertEqual((m["total_pct"],m["met"],m["cancellation"],m["cgm_inside"]), (25.,1,1,552))
        self.assertIsNone(m["opposite"])
        self.assertEqual(difference({1:a},{1:b},("met","total","opposite")),
                         dict(met=-100.,total=50.,opposite=None))
        with self.assertRaises(ValueError):
            difference({1:a},{2:b},("met",))
        with self.assertRaises(ValueError):
            day_row("pulseUp",1,Difference(0,0,0,1),data)

    def test_permutation_and_duplicate_rejected(self):
        c = Case("adapt",3,4101,"stable","fixed")
        grid = [dict(arm=c.arm,subject=c.subject,seed=c.seed,scenario=s,day=t,rate=0,micro=0,meal=0,denominator=1)
                for s,t in product(EVENTS,range(1,PERIOD+1))]
        self.assertEqual(set(decode(c,grid)), set(EVENTS))
        for broken in (grid[:-1], grid[::-1], [grid[0],*grid[:-1]], [dict(grid[0],rate=1),*grid[1:]]):
            with self.assertRaises(ValueError):
                decode(c, broken)


if __name__ == "__main__":
    unittest.main()
