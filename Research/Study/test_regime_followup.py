from fractions import Fraction
from unittest import TestCase

from regime_feedback import SIZE
from regime_followup import comparison, describe, reports, strata, timing


def pair(low, in_range, edits, n, seed):
    row = dict(subject=1, seed=seed, meal="memory", review="standard", observed=n, sensorIn=in_range,
               sensorLow=low, sensorVeryLow=0, plasmaIn=1300, plasmaLow=12, plasmaVeryLow=0,
               edits=edits, rescues=1, blocked=0, reductions=2)
    event = dict(shape="separated", change=-120, observed=96, postStart=789, postEnd=885, plasma=96,
                 sensorIn=85, sensorLow=low, sensorVeryLow=0, plasmaIn=78, plasmaLow=0, plasmaVeryLow=0,
                 postEdits=edits, postRescues=0)
    return row, event


class RegimeEvaluationTests(TestCase):
    def setUp(self):
        self.up = {"joint": pair(4, 1200, 0, 1920, 15), "control": pair(3, 1194, 2, 1920, 15)}
        self.down = {"joint": pair(1, 1500, 1, 2000, 16), "control": pair(4, 1580, 0, 2000, 16)}

    def test_paired_means_and_count_people_only_once(self):
        result = describe([comparison(d, "joint", "control") for d in (self.up, self.down)])
        self.assertEqual(result["histories"], 2)
        self.assertEqual(result["sensorLowDelta"], float((Fraction(100, 1920)-Fraction(300, 2000))/2))
        self.assertEqual(result["plasmaN"], 2*SIZE)
        self.assertEqual(result["sensorInWorse"], 1)
        self.assertEqual(result["sensorLowWorse"], 1)
        self.assertEqual(result["eitherWorse"], 2)
        self.assertEqual(result["plasmaWorse"], 0)
        self.assertEqual(result["edits"], 1)
        self.assertEqual(result["editsBase"], 2)
        self.assertEqual(result["editsDelta"], -.5)
        self.assertEqual(result["editsMore"], 1)
        self.assertEqual(result["editsFewer"], 1)
        self.up["joint"][0]["sensorIn"] = 1100
        result = describe([comparison(self.up, "joint", "control")])
        self.assertEqual(result["sensorInWorse"]+result["sensorLowWorse"], 2)
        self.assertEqual(result["eitherWorse"], 1)

    def test_post_period(self):
        result = describe([comparison(d, "joint", "control", True) for d in (self.up, self.down)])
        self.assertEqual(result["plasmaN"], 192)
        self.assertEqual(result["sensorLowDelta"], float(Fraction(-100, 96)))
        self.assertEqual(result["postEditsMore"], 1)
        self.up["joint"][1]["postEnd"] -= 1
        self.assertRaises(ValueError, comparison, self.up, "joint", "control", True)

    def test_labels(self):
        arms = dict(self.up, zero=self.up["joint"], long=self.up["control"])
        self.assertEqual(list(strata(arms["joint"][1])),
                         [("all", "both"), ("separated", "both"), ("separated", "down")])
        items = {(("simglucose", "memory", "standard"), 1, 15): arms}
        # Add a fixed-profile case to exercise both reporting paths.
        other = {}
        for arm, (base, e) in arms.items():
            first = dict(base, review="fixed", edits=0)
            event = dict(e, review="fixed", response_h=12., return_h=None, wrong_h=None,
                         second_h=None, second_wrong_h=None, first_possible=1, return_possible=1,
                         second_possible=0, false_shift=None)
            other[arm] = first, event
        items[(("simglucose", "memory", "fixed"), 1, 15)] = other
        data = reports(items)
        self.assertEqual(len(data["post-pulse.csv"].splitlines()), 21)
        self.assertEqual(len(data["effects.csv"].splitlines()), 31)
        self.assertEqual(len(data["response.csv"].splitlines()), 13)
        self.assertRaises(ValueError, timing, [dict(review="standard")])

    def test_return_without_movement(self):
        event = dict(review="fixed", response_h=None, return_h=7., wrong_h=None,
                     second_h=None, second_wrong_h=None, first_possible=1, return_possible=1,
                     second_possible=0, false_shift=None)
        result = timing([event, dict(event, response_h=19., return_h=None)])
        self.assertEqual((result["return_n"], result["prior_hit"], result["return_after_hit"]), (1, 1, 0))
        self.assertEqual((result["response_by24"], result["first_possible"]), (1, 2))
