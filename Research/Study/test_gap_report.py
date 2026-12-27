from unittest import TestCase

from gap_report import PRIMARY, compare, summary, validate
from gaps import SCHEDULES, burden, history, missing, reproduce_events
from metrics import Case, DAY, START, timing
from test_gaps import track


def fixture(pattern, scene, policy):
    c = Case("combined", 3, 4101, scene, policy)
    mask = missing(pattern, 3, 4101, 0)
    rows = track(mask)
    for i, row in enumerate(rows):
        review = "stable" if policy == "standard" and i > START and i % DAY == 0 else "none"
        row.update(plasma=115, nadir=114.9, review=review, state="waiting" if i in mask else "tracking")
    markers = reproduce_events(rows, "partial")
    r = dict(subject=c.subject, seed=c.seed, scenario=scene, policy=policy, pattern=pattern, mode="partial",
             sha256="d"*64, drive="a"*64, **burden(rows[START:]),
             **timing(scene, [1.]*(DAY*6), 1.), **history(rows, markers, mask, "partial"))
    return c, {k: "" if v is None else str(v) for k, v in r.items()}


class GapReportTests(TestCase):
    def test_denominators(self):
        for pattern in SCHEDULES:
            c, raw = fixture(pattern, "pulseDown", "standard")
            row = validate(raw, c, pattern, "partial")
            self.assertEqual(row["tir"], 100)
            self.assertEqual(row["reviews"], 5)
            report = summary("primary", ("standard", c.scenario, pattern, "partial"), [row])
            self.assertEqual(report["returned_all"], 1)
            self.assertEqual(report["returned_among_hits"], 0)
            self.assertIsNone(report["return_hits_h"])
            self.assertEqual(report["restricted_h"], 24)
            raw["sensor_n"] = str(row["sensor_n"]-1)
            self.assertRaises(ValueError, validate, raw, c, pattern, "partial")

    def test_thresholds(self):
        groups = {}
        for scene in ("up", "down"):
            c, raw = fixture("pair", scene, "fixed")
            row = validate(raw, c, "pair", "partial")
            control = [dict(row, subject=id) for id in range(3, 11)]
            groups["fixed", scene, "pair", "restart"] = control
            groups["fixed", scene, "pair", "partial"] = control
        conditions = list(compare("primary", groups))
        self.assertEqual(len(PRIMARY), 8)
        self.assertEqual(len(conditions), 16)
        self.assertEqual(sum(r["point_pass"] for r in conditions), 12)
        self.assertEqual(sum(r["interval"] == "contradicts" for r in conditions), 4)
        original = groups["fixed", "up", "pair", "restart"]
        groups["fixed", "up", "pair", "partial"] = [dict(r, hit72=1, restricted_h=30) for r in original]
        conditions = list(compare("primary", groups))
        self.assertEqual(sum(r["point_pass"] for r in conditions), 14)

    def test_return_censoring_and_tampering(self):
        c, raw = fixture("random", "stable", "fixed")
        row = validate(raw, c, "random", "partial")
        self.assertIsNone(row["return_h"])
        self.assertIsNone(row["restricted_h"])
        for k, v in (("edits", "1"), ("hit72", "0"), ("return_h", "12"), ("clock_sha256", "z"*64),
                     ("distance", "nan"), ("model_n", "1727"), ("updates", "2000"), ("first_missing", "500")):
            with self.subTest(field=k), self.assertRaises(ValueError):
                validate({**raw, k: v}, c, "random", "partial")
