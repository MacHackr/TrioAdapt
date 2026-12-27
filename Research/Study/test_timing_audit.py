from dataclasses import replace
import unittest

from metrics import Case, DAY, LENGTH, START
from notice import encode
from prefix import HEADER
from review_bound import model
from timing_audit import appointment, audit, canonical, counts, grid, reconstruct, verify_event


class TestTimingAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models = model()[0]

    def example(self, kind, value=110):
        case = Case("memory", 301, 9201, "stable", kind)
        rows = [dict(step=i, cgm=value, review="none", scale=1.) for i in range(LENGTH)]
        signals = []
        locked, scale = False, 10
        for day in range(1, 6):
            idx = START + day*DAY
            result = appointment(self.models, kind, day, locked, [value]*DAY)
            potential = ("blocked" if locked else "down") if value < 70 else "stable"
            actual = potential if result["invitation"] != "omitted" else "none"
            if actual == "down":
                scale -= 1
            locked = actual == "down"
            signals.append(dict(decision=result, potential=potential, actual=actual))
            rows[idx]["review"] = actual
            for i in range(idx, idx+DAY):
                rows[i]["scale"] = scale / 10
        return case, rows, signals

    def test_isolation(self):
        for kind in ("bound", "hybrid"):
            left = [110]*DAY
            before = appointment(self.models, kind, 2, False, left)
            for x in (None, 39, 70, 181, 400):
                self.assertEqual(appointment(self.models, kind, 2, False, left[:-2]+[x, x]), before)
                other = appointment(self.models, kind, 2, False, left[:216]+[x]*72)
                self.assertEqual(other["proposal"], before["proposal"])
        self.assertNotIn("prior", appointment(self.models, "bound", 5, False, [110]*DAY)["proposal"])
        with self.assertRaises(ValueError):
            appointment(self.models, "late", 1, False, [110]*DAY)

    def test_records(self):
        for kind in ("bound", "hybrid"):
            for value in (49, 69, 110):
                case, rows, signals = self.example(kind, value)
                logs = reconstruct(self.models, case, rows, signals)
                totals = counts(logs)
                self.assertEqual(totals["actionable"], 3 if value < 70 else 0)
                self.assertEqual(totals["missed"], 0)
                self.assertEqual(totals["lead_0"], totals["actionable"])
                self.assertEqual(totals["lead_15"], 3 if value < 70 else 5)
                for key in ("potential", "actual"):
                    false = [dict(signals[0], **{key: "limit"}), *signals[1:]]
                    with self.assertRaises(ValueError):
                        reconstruct(self.models, case, rows, false)
                with self.assertRaises(ValueError):
                    counts(logs[:-1])
                with self.assertRaises(ValueError):
                    verify_event(dict(logs[0], missed=1))

    def test_bound_and_order(self):
        masks = grid([110]*DAY, False)
        self.assertEqual(masks["mask_0"], 0)
        self.assertEqual(masks["mask_10"], 0)
        self.assertEqual(masks["mask_15"], 1)
        case, rows, signals = self.example("bound")
        logs = reconstruct(self.models, case, rows, signals)
        with self.assertRaises(ValueError):
            verify_event(dict(logs[0], mask_10=2))
        with self.assertRaises(ValueError):
            verify_event(dict(logs[0], early=1))
        with self.assertRaises(ValueError):
            verify_event(dict(logs[0], actual="up"))
        with self.assertRaises(ValueError):
            verify_event(dict(logs[0], invitation="advance"))

    def test_canonical_annotations_only(self):
        case, rows, signals = self.example("bound")
        logs = reconstruct(self.models, case, rows, signals)
        line = b"1,110,110,100,1,1,1,0,0,0,none,1.00,0,1.0,0,0,0,0,1,0,0,0.083333\n"
        raw = HEADER+line*LENGTH
        result = canonical(raw, logs)
        self.assertEqual(result.count(b",stable,"), 5)
        self.assertEqual(result.replace(b",stable,", b",none,"), raw)
        with self.assertRaises(ValueError):
            canonical(raw, [dict(logs[0], potential="down"), *logs[1:]])
        with self.assertRaises(ValueError):
            canonical(raw, [dict(logs[0], actual="up"), *logs[1:]])
        with self.assertRaises(ValueError):
            canonical(raw[:-len(line)], logs)

    def test_wrong_arms_do_not_reach_scoring(self):
        source = Case("memory", 302, 9201, "stable", "standard")
        evidence = dict(controller="memory", subject=302, seed=9201, scenario="stable", traces=[{"plan": "x"}]*2)
        with self.assertRaises(ValueError):
            audit(self.models, source, HEADER*2, encode(evidence), {})
        with self.assertRaises(ValueError):
            audit(self.models, replace(source, arm="combined"), HEADER*2, encode(evidence), {})


if __name__ == "__main__":
    unittest.main()
