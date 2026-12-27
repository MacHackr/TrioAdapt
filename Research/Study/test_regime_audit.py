from collections import Counter
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from regime_audit import (FIELDS, QUANTA, HOUR, LENGTH, SHAPES, SOURCES, NOISE, STEPS, design, features,
                          glucose, hidden, quantize, validate_block, validate_tape)
from regime_runner import COLUMNS, GROUPS, planned, prepare


def trace():
    return [dict(cgm=110 + t % 50, reported=0, rescue=0, total=1/12, rate=1., meal=0.) for t in range(LENGTH)]


class RegimeInputTests(unittest.TestCase):
    def test_splits(self):
        earlier = set()
        for stage, count in zip(GROUPS, (48, 2304, 384, 384, 384), strict=True):
            group = set(planned(stage))
            self.assertEqual(len(group), count)
            self.assertFalse(earlier & group)
            earlier |= group
            if stage != "pilot":
                matrix = Counter((d["shape"], d["history"], d["signal"]) for d in (design(*k) for k in group))
                total = len(SHAPES) * len(SOURCES) * len(NOISE)
                self.assertEqual(len(matrix), total)
                self.assertEqual(set(matrix.values()), {count // total})
        self.assertEqual(len(set(COLUMNS)), len(COLUMNS))
        self.assertEqual(len(FIELDS), 25)
        self.assertEqual(len(STEPS), 191)
        for subject in (4, 103, 207, 308, 401, 907):
            self.assertRaises(ValueError, design, subject, 9992)

    def test_observed_times_only(self):
        g = [104+2*k if k not in (0, 3, 5, 6) else None for k in range(HOUR)]
        n, low, _, slope = glucose(g)
        self.assertEqual(n, 8)
        self.assertEqual(low, 106)
        self.assertAlmostEqual(slope, 24)
        g[4] = None
        self.assertIsNone(glucose(g)[3])
        self.assertEqual(glucose([None]*12), (0, -1, [], None))
        self.assertEqual(quantize(-.5, 1), -1)
        self.assertEqual(quantize(.5, 1), 1)

    def test_landmark_precedes_new_meal(self):
        rows = trace()
        profile = dict(hourly=1., sensitivity=40., gramsPerUnit=10.)
        original = list(features(rows, profile))
        self.assertEqual(original[0]["features"][19], 0)
        rows[12]["reported"] = 25.
        altered = list(features(rows, profile))
        self.assertEqual(original[0], altered[0])
        self.assertNotEqual(original[1], altered[1])
        self.assertGreater(altered[1]["features"][11], 0)
        self.assertLess(altered[1]["features"][15], 0)
        rows[11]["rate"] = rows[11]["total"] = 0.
        first = next(features(rows, profile))
        self.assertNotEqual(original[0], first)
        validate_block(first, HOUR)
        first["features"][0] = 12 * QUANTA + 1
        self.assertRaises(ValueError, validate_block, first, HOUR)

    def test_timing_and_hidden_assignment(self):
        d = design(1, 9993)
        rows = trace()
        d["signal"] = "ordinary"
        for tick, row in enumerate(rows):
            truth = math.exp(hidden(d, tick))
            row.update(peripheral=truth, hepatic=truth, scale=math.exp(d["profileOffset"]/1000),
                       review="none", absorption=d["digestion"]/1000)
        validate_tape(d, rows)
        at = d["onset"]
        self.assertEqual(rows[at-1]["peripheral"], 1.)
        self.assertNotEqual(rows[at]["peripheral"], 1.)
        rows[at-1]["peripheral"] = rows[at]["peripheral"]
        self.assertRaisesRegex(ValueError, "hidden", validate_tape, d, rows)

    def test_isolation(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            product = root/"program"
            product.write_bytes(b"fixture")
            cache, identity = prepare("pilot", product, root)
            self.assertEqual(cache, root/"pilot")
            self.assertEqual(identity["histories"], 48)
            product.write_bytes(b"another program")
            self.assertRaises(ValueError, prepare, "pilot", product, root)
