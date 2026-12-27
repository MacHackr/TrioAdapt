from unittest import TestCase

import numpy as np

from regime_audit import HOUR, DAY, LENGTH, design
from regime_filter import discretize
from regime_tracking import AXIS, delay, probability_checks, timing


class TrackingMeasures(TestCase):
    def setUp(self):
        self.hidden = {**design(1, 9993), "onset": 27*HOUR, "change": -240}
        self.start = self.hidden["onset"]
        self.series = np.where(AXIS > self.start, -.18, 0.)

    def test_completed_not_started(self):
        hits = AXIS > self.start
        self.assertEqual(delay(self.start, LENGTH, hits), 6.)
        self.assertEqual(delay(self.start+4, LENGTH, hits), 6+8/12)
        self.assertIsNone(delay(self.start, self.start+71, hits))
        hits[AXIS == self.start+HOUR] = False
        self.assertEqual(delay(self.start, LENGTH, hits), 6.)
        hits[AXIS == self.start+2*HOUR] = False
        self.assertEqual(delay(self.start, LENGTH, hits), 7.)

    def test_pulse_and_recovery(self):
        d = {**self.hidden, "shape": "pulse", "duration": DAY}
        self.series[AXIS > self.start+DAY] = 0.
        row = timing(d, self.series)
        self.assertEqual(row["response_h"], 6)
        self.assertIsNone(row["wrong_h"])
        self.assertEqual(row["return_h"], 6.)
        absent = timing(d, np.zeros_like(self.series))
        self.assertIsNone(absent["response_h"])
        self.assertEqual(absent["return_h"], 6.)
        brief = timing({**d, "duration": 60}, self.series)
        self.assertIsNone(brief["response_h"])

    def test_reversal_and_stable(self):
        d = {**self.hidden, "shape": "reversal", "duration": DAY}
        self.series[AXIS > self.start+2*DAY] = .20
        row = timing(d, self.series)
        self.assertEqual(row["response_h"], 6.)
        self.assertEqual(row["second_h"], 6.)
        self.assertIsNone(row["second_wrong_h"])
        opposed = timing(d, -self.series)
        self.assertEqual(opposed["wrong_h"], 6.)
        self.assertEqual(opposed["second_wrong_h"], 6.)
        stable = timing({**d, "shape": "stable"}, self.series)
        self.assertEqual(stable["false_shift"], 1)
        self.assertIsNone(stable["response_h"])

    def test_uncertainty(self):
        truth = np.array([[-.24, 0., .24, -.36, .12]])
        predicted = np.array([[-.24, -.24, -.24, -.36, 0.]])
        result = probability_checks(discretize(predicted), truth)
        self.assertEqual(result["certain"][0], 4)
        self.assertEqual(result["correct"][0], 2)
        self.assertEqual(result["neutral"][0], 1)
        self.assertEqual(result["opposite"][0], 1)
        self.assertEqual(result["covered"][0], 2)
        self.assertEqual(result["width"][0], 0)
        self.assertRaises(ValueError, probability_checks, discretize(predicted)*2, truth)
