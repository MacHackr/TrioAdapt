from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from campaign import write_summary
from metrics import Case, DAY
from sensor import DURATION, TRACES
from sensor_report import NUMERIC, check_nominal, load_plan, quartet, validate, value


def example(fault="ordinary", route="00"):
    gap = fault == "gap15" and route[0] == "1"
    return {**dict.fromkeys(NUMERIC, 0), "valid": DURATION - 36 * gap,
            "d2_valid": DAY - 6 * gap, "d2_tir": 270, "tir": 1600,
            "plasma_tir": 1580, "tbr70": 32, "tbr54": 2, "response": 1}


def reference():
    x = example()
    record = {k: 100*x[k]/DURATION
              for k in ("tir", "tbr70", "tbr54", "plasma_tir", "plasma_tbr70", "plasma_tbr54")}
    return dict(**record, rescues=0, d2_tir=100*270/DAY, false_shift=1, hit144=0,
                stimuli="f"*64, sha256="d"*64)


class SensorReportTests(TestCase):
    def test_channels_exact_contrasts(self):
        rows = {key: example(*key) for key in TRACES}
        for route, n in zip(("10", "01", "11"), (2, 5, 11), strict=True):
            rows["driftLow", route]["rescues"] = n
        effects = quartet(rows, "driftLow", "rescues")
        self.assertEqual(effects["total"], (11, 0))
        self.assertEqual(effects["interaction"], (9, 5))
        self.assertEqual(effects["return"], (Fraction(13, 2), Fraction(5, 2)))
        self.assertEqual(effects["forecast"], (8, 1))
        self.assertEqual(value(example(), "response"), 100)
        self.assertEqual(quartet(rows, "gap15", "d2_tir")["total"],
                         (Fraction(27000, DAY - 6), Fraction(27000, DAY)))
        self.assertEqual(quartet(rows, "gap15", "plasma_tir")["total"],
                         (Fraction(158000, DURATION),)*2)

    def test_coverage_and_exposures(self):
        for fault, route in TRACES:
            validate(example(fault, route), fault, route)
        self.assertRaises(ValueError, validate, example(), "gap15", "10")
        self.assertRaises(ValueError, validate, example("gap15", "11"), "gap15", "01")
        for bad in (dict(tir=1700), dict(d2_tir=1), dict(response=2), dict(tbr70=-1),
                    dict(gap54=1), dict(hidden54=1), dict(apparent54=3), dict(rescue_at_least70=1)):
            self.assertRaises(ValueError, validate, {**example(), **bad}, "ordinary", "00")
        check_nominal(example(), reference(), "stable")
        self.assertRaises(ValueError, check_nominal, example(), reference(), "up")
        self.assertRaises(ValueError, check_nominal, {**example(), "tir": 1599}, reference(), "stable")

    def test_readback_rejects_unpaired_incomplete_or_reused_diagnostics(self):
        cases = [Case(arm, 3, 4101, "stable", "fixed") for arm in ("adapt", "combined")]
        existing = dict.fromkeys(cases, reference())
        rows = [dict(plan="primary", arm=c.arm, subject=c.subject, seed=c.seed, scenario=c.scenario,
                     source_sha256="d"*64, diagnostic_sha256=c.arm[0]*64, fault=f, route=r, **example(f, r))
                for c in cases for f, r in TRACES]
        with (TemporaryDirectory() as tmp, patch("sensor_report.sources", return_value=cases),
              patch("sensor_report.dataset", return_value=existing)):
            path = Path(tmp)/"source.csv"
            write_summary(path, rows)
            self.assertEqual(set(load_plan("primary", path)), set(cases))
            for invalid in (rows[1:], rows[:-1], rows + [rows[-1]], [rows[1], rows[0], *rows[2:]],
                            [{**r, "diagnostic_sha256": "a"*64} for r in rows],
                            [{**r, "source_sha256": "b"*64} for r in rows],
                            [rows[0], {**rows[1], "diagnostic_sha256": "f"*64}, *rows[2:]]):
                write_summary(path, invalid)
                self.assertRaises(ValueError, load_plan, "primary", path)
