"""Independent TA-14 boundary and negative tests; no reserved test output."""
import unittest

from deferral import (COUNTS, FEATURES, LATER, PLANS, Model, check_counts, counts, decide,
                      features, label, percentages, tasks)
from deferral_check import need, review, validate_tape
from metrics import DAY, LENGTH, START
from offset_check import stimuli


class Design(unittest.TestCase):
    def test_denominators(self):
        for group, n in {"pilot": 48, "fit": 768, "select": 384, "test": 576}.items():
            subset = tasks(group)
            self.assertEqual(len(set(subset)), n)
            self.assertEqual(len(subset), n)
            self.assertEqual(len({(v.subject, v.seed) for v in subset}), n)
        self.assertEqual(sum(len(x.controllers) for group in PLANS for x in tasks(group)), 1040)
        self.assertEqual(tasks("pilot")[0].phase_initial(), (0, .85))
        self.assertEqual(tasks("fit")[-1].phase_initial(), ((43*5+103*127) % DAY, 1))
        self.assertEqual(tasks("select")[1].phase_initial(), ((43+103*128) % DAY, 1.15))
        self.assertEqual(tasks("coordination")[0].controllers, ("combined", "memory"))
        self.assertEqual(tasks("offset")[0].stage, "repeat")
        with self.assertRaises(ValueError):
            tasks("arbitrary")

    def test_program_inputs(self):
        task = tasks("pilot")[0]
        rows = [dict(grams=g, reported=d, noise=n, peripheral=need("up", t-START),
                     hepatic=need("up", t-START), absorption=1., cgm=120)
                for t, (g, d, n) in enumerate(stimuli(task.subject, 0, task.seed))]
        validate_tape(task, rows)
        rows[START]["cgm"] = None
        with self.assertRaises(ValueError):
            validate_tape(task, rows)
        self.assertEqual(need("briefUp", 71), 1.25)
        self.assertEqual(need("briefUp", 72), 1)
        self.assertEqual(need("rampDown", 3*DAY), .75)
        self.assertEqual(need("reverse", 3*DAY), .75)
        self.assertEqual(need("pulseDown", DAY), 1.)


class Causality(unittest.TestCase):
    def test_features(self):
        values = [70]*10 + [180]*132 + [100]*71 + [171] + [110]*48 + [251]*18 + [399]*6
        expected = [100, -48, 24, 10, 13, 100, 29, 100, 100, 69, 24, 0, 0, 100, 24]
        self.assertEqual(features(values), expected)
        self.assertEqual(features([400]*286)[-1], 100)
        self.assertEqual(features([39]*286)[4], -100)
        for wrong in (values[1:], [None]+values[1:], [100.]+values[1:], [True]+values[1:], [401]+values[1:]):
            with self.assertRaises(ValueError):
                features(wrong)
        for wrong in ((1,)*14, (1,)*14+(10**9+1,), (1.,)*15):
            with self.assertRaises(ValueError):
                Model(wrong, 0)
        with self.assertRaises(ValueError):
            Model((1,)*15, 2*10**12+1)

    def test_gate(self):
        high = [199]*286
        yes = Model((-1,)+(0,)*14, -100)
        no = Model(yes.weights, -99)
        for prefix, bits in (([None]+high[1:], 2), ([69]+high[1:], 2), ([53]+high[1:], 3)):
            result = decide("learned", 1, prefix, False, False, yes)
            self.assertEqual((result["directions"], result["scheduled"]), (bits, True))
            self.assertNotIn("score", result)
        for day in (1, 4):
            self.assertTrue(decide("learned", day, high, False, False, yes)["deferred"])
            self.assertTrue(decide("learned", day, high, False, False, no)["scheduled"])
        self.assertNotIn("features", decide("learned", 5, high, False, False, yes))
        self.assertNotIn("score", decide("learned", 2, high, False, True, yes))
        self.assertFalse(decide("learned", 1, high, True, False, yes)["scheduled"])
        self.assertTrue(decide("daily", 1, high, True, False)["scheduled"])
        for n in (285, 287, 288):
            with self.assertRaises(ValueError):
                decide("first", 1, [190]*n, False, False)

    def test_two_unknown_readings_and_subsequent_unlock(self):
        prefix = [181]*71+[120]*215
        first = decide("first", 1, prefix, False, False)
        result = []
        for end, proposal in (([180]*2, "stable"), ([181]*2, "up")):
            values = [120]*START+prefix+end+[200]*DAY+[120]*(4*DAY)
            rows = [dict(step=t, cgm=v) for t, v in enumerate(values)]
            self.assertEqual(len(rows), LENGTH)
            records = [dict(decision=first, potential=proposal, actual="none")]
            for day in range(2, 6):
                d = decide("first", day, [200 if day == 2 else 120]*286, day == 3, True)
                records.append(dict(decision=d, potential="up" if day == 2 else "stable",
                                    actual="up" if day == 2 else "none"))
            evidence = dict(policy="first", controller="adapt", reviews=records)
            summary, clock = review(rows, "first", evidence, None)
            self.assertEqual(clock[START+2*DAY], ("up", 11))
            self.assertEqual(summary["executed"], 2)
            result.append(tuple(summary[k] for k in FEATURES))
            records[-1]["actual"] = "down"
            with self.assertRaises(ValueError):
                review(rows, "first", evidence, None)
        self.assertEqual(*result)


class Loss(unittest.TestCase):
    def test_target(self):
        empty = dict.fromkeys(COUNTS, 0)
        before = dict(**empty, **{LATER+k: 0 for k in COUNTS}, opportunity=1, edits=2)
        before.update(observed=1440, next_observed=240)
        same = dict(before)
        self.assertEqual(label(before, same), 0)
        self.assertEqual(label(before, dict(same, edits=3)), -100)
        saved = dict(before, edits=1)
        self.assertEqual(label(before, saved), 100)
        for prefix in ("", LATER):
            for unit in ("outside", "plasma_outside", "rescues"):
                loss = dict(saved)
                loss[prefix+unit] = 1
                self.assertEqual(label(before, loss), -100)
        unequal = dict(saved, observed=1439)
        with self.assertRaises(ValueError):
            label(before, unequal)
        with self.assertRaises(ValueError):
            check_counts(dict(saved, low=1))
        self.assertIsNone(label(dict(before, opportunity=0), dict(same, opportunity=0)))

    def test_missing_fields_and_boundaries(self):
        sample = dict(cgm=120, plasma=120, rescue=0)
        rows = [sample]*(DAY-5)+[dict(sample, cgm=v, plasma=v or 53) for v in (None, 54, 70, 180, 181)]
        output = counts(rows)
        self.assertEqual(tuple(output.values()), (287, 2, 1, 0, 3, 2, 1, 0))
        values = percentages({LATER+k: n for k, n in output.items()}, LATER)
        self.assertEqual(values[0]*287, 200)
        self.assertEqual(values[5]*288, 100)
        with self.assertRaises(ValueError):
            counts(rows[:100])


if __name__ == "__main__":
    unittest.main()
