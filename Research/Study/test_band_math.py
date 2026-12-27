from copy import deepcopy
from unittest import TestCase

from band_math import Audit, Delayed, compare, pinball
from metrics import LENGTH


class Quantiles(TestCase):
    def test_ties_and_loss(self):
        for p in (.1, .5, .9):
            self.assertEqual(pinball(120, 120, p), 0)
            self.assertAlmostEqual(pinball(100, 120, p), (1-p)*20)
            self.assertAlmostEqual(pinball(120, 100, p), p*20)
        d = Delayed(12, True)
        for _ in range(12):
            self.assertEqual(d.predict(120, 120, 0), (90, 120, 150, 0))
        for y in (90, 120, 150):
            d.predict(y, 120, 1)
        self.assertEqual(d.shifts(0), (-147, 5, 147))
        self.assertEqual(d.shifts(1), (-150, 0, 150))
        self.assertEqual(d.cells[0].underMiddle, 1)

    def test_invalid_breaks_while_duplicates_persist(self):
        a = Audit("onlineBand")
        for _ in range(13):
            a.feed(120)
        self.assertEqual((a.valid, a.rejected, a.warming), (6, 5, 2))
        a.feed(120, restart=True)
        for y in (121, 122, 200, 201, 202, 203, None, 121, 120, 119):
            a.feed(y)
        r = a.report()
        self.assertEqual((r["segments"], r["warming"], r["rejected"]), (4, 8, 7))
        self.assertEqual(r["cells"][0]["dropped"], 8)
        self.assertEqual(r["cells"][2]["pending"], 1)

    def test_scored_in_the_context_of_issue(self):
        a = Audit("onlineBand")
        for i in range(33):
            a.feed(120+i%2, i == 0)
        cells = a.report()["cells"]
        self.assertEqual([x["issued"] for x in cells], [9, 22, 9, 22])
        self.assertEqual([x["scored"] for x in cells], [0, 19, 0, 1])
        self.assertEqual(cells[3]["fixedUpperLoss"], cells[3]["upperLoss"])

    def test_count_identity_in_adversarial_sequences(self):
        for h in (12, 30):
            d = Delayed(h, True)
            delta = [-150, 0, 150]
            history = []
            for t in range(12000):
                y = 39 if t % 6000 < 3000 else 400
                anchor = 439-y
                if t >= h:
                    l, m, u = history[t-h]
                    delta[0] += 1-10*(y < l)
                    delta[1] += 5-10*(y < m)
                    delta[2] += 10*(y > u)-1
                forecast = tuple(anchor+z/5 for z in delta)
                history.append(forecast)
                self.assertEqual(d.predict(y, anchor, 0)[:3], forecast)
            self.assertLessEqual(d.cells[0].maxAbsolute, 1805+9*(h+1))
            self.assertGreater(d.cells[0].maxAbsolute, 1805)
            self.assertGreater(d.cells[0].crossed, 0)
            self.assertEqual(d.cells[0].scored, 12000-h)

    def test_frozen_comparator_and_reset(self):
        for name in ("staticBand", "onlineBand"):
            a = Audit(name)
            for i in range(LENGTH):
                a.feed(None if i % 499 == 0 else 120+i%9, i % 103 == 7, i == 1245)
            r = a.report()
            self.assertEqual((r["segments"], r["warming"], r["rejected"]), (6, 12, 5))
            for c in r["cells"]:
                self.assertGreater(c["scored"], 0)
                if name == "staticBand":
                    self.assertEqual(c["maxAbsolute"], 150)
                    for k in ("lowerLoss", "middleLoss", "upperLoss", "below", "underMiddle", "above"):
                        self.assertEqual(c[k], c["fixed"+k[0].upper()+k[1:]])
            with self.assertRaises(ValueError):
                a.feed(110)
        with self.assertRaises(ValueError):
            Audit("static")
        with self.assertRaises(ValueError):
            Audit("onlineBand").feed(True)

    def test_counts_are_exact_even_for_json_booleans(self):
        r = Audit("staticBand").report()
        compare(r, deepcopy(r))
        for k, value in [("scored", False), ("steps", 12.), ("upperLoss", float("nan")), ("lowerLoss", 2e-6)]:
            v = deepcopy(r)
            v["cells"][0][k] = value
            with self.assertRaises(ValueError):
                compare(r, v)
        v = deepcopy(r)
        v["cells"][0]["lowerLoss"] = 1e-7
        compare(r, v)
