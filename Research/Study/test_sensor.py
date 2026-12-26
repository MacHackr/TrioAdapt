from unittest import TestCase
import gzip

import numpy as np

from metrics import Case, DAY, LENGTH, START
from sensor import FAULTS, PLANS, TRACES, counts, disturbance, inspect, observe, sources, start_clock, verify_rescues
from sensor_runner import pack, unpack


class SensorTests(TestCase):
    def test_exact_matrix_and_offsets(self):
        planned = [c for plan in PLANS for c in sources(plan)]
        self.assertEqual(len(planned), 560)
        self.assertEqual(len(TRACES) * len(planned), 12320)
        self.assertEqual(start_clock(Case("adapt", 106, 8102, "up", "fixed")), 36)
        self.assertEqual(start_clock(Case("combined", 208, 9101, "down", "fixed")), 272)
        for t in (0, 3, 26, 107, 159, 271, 287):
            for fault, duration in zip(FAULTS[:3], (6, 9, 14), strict=True):
                x = disturbance(fault, t)
                marked = np.flatnonzero(x)
                self.assertEqual(len(marked), duration * 2)
                self.assertEqual((marked[0] + t) % DAY, 26)
                self.assertEqual(marked[duration] - marked[0], DAY*3)
            self.assertEqual(np.isnan(disturbance("gap15", t)).sum(), 36)
            self.assertEqual(np.count_nonzero(disturbance("repeated55", t)), 54)
            self.assertEqual(np.count_nonzero(disturbance("driftHigh", t)), 576)
            self.assertTrue(np.array_equal(disturbance("driftHigh", t), -disturbance("driftLow", t)))

    def test_rounded_readings_and_rescues(self):
        examples = np.array([38., 55.5, 56.49, 400.9, np.nan])
        expected = np.array([39, 56, 56, 400, np.nan])
        self.assertTrue(np.array_equal(observe(examples, 0, 0), expected, equal_nan=True))
        readings, rescues = np.full(LENGTH, 120.), np.zeros(LENGTH)
        readings[:20] = 45.
        readings[7] = np.nan
        rescues[[1, 9, 15]] = 15
        verify_rescues(readings, rescues)
        rescues[7] = 15
        self.assertRaises(ValueError, verify_rescues, readings, rescues)

    def test_routing_cannot_change_the_causal_prefix(self):
        noise = np.zeros(LENGTH)
        ordinary = {k: np.full(LENGTH, v) for k, v in [
            ("plasma", 124.), ("tissue", 120.), ("sensor", 120.), ("rescueSensor", 120.), ("rescue", 0.), ("factor", 1.)
        ]}
        path = {k: v.copy() for k, v in ordinary.items()}
        record = {**path, "fault": "gap15", "route": "10"}
        case = ("gap15", "10")
        self.assertRaisesRegex(ValueError, "wrong sensor", inspect, record, case, noise, 0, ordinary)
        path["sensor"][np.isnan(disturbance("gap15", 0))] = np.nan
        world = inspect(record, case, noise, 0, ordinary)
        self.assertEqual(counts(world, "stable")["valid"], 1692)
        path["plasma"][START+25] += 1
        self.assertRaisesRegex(ValueError, "diverged", inspect, record, case, noise, 0, ordinary)

    def test_cache_integrity(self):
        self.assertEqual(unpack(pack(b"123", b"{}")), (b"123", b"{}"))
        self.assertRaises(ValueError, unpack, gzip.compress(b"\0" * 10))
