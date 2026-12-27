from unittest import TestCase

from necessity import (Branch, Bound, DAY, FULL, LENSES, MASKS, N, POSSIBLE, bounds,
                       classify, loss_vector, meets, minimum, partition, relation)


def losses(out=0, low=0, severe=0, rescue=0, day=1, plasma=0):
    days = [0]*18
    days[3*(day-1):3*day] = (out, low, severe)
    return (out, low, severe, plasma, 0, 0, rescue, *days)


class NecessityTests(TestCase):
    def test_denominators(self):
        row = dict(coverage=100, plasma_coverage=100, tir=100*(N-3)/N, tbr70=100/N, tbr54=0,
                   plasma_tir=100, plasma_tbr70=0, plasma_tbr54=0, rescues=1)
        for day in range(1, 7):
            row[f"d{day}_tir"] = 100 if day > 1 else 100*(DAY-3)/DAY
            row[f"d{day}_tbr70"] = 0 if day > 1 else 100/DAY
            row[f"d{day}_tbr54"] = 0
        self.assertEqual(loss_vector(row), losses(3, 1, rescue=1))
        for key, x in (("coverage", 99), ("d1_tir", 100), ("tbr54", 1), ("rescues", -1), ("tbr70", .123)):
            self.assertRaises(ValueError, loss_vector, {**row, key: x})

    def test_no_tradeoff_or_cross_day_compensation(self):
        baseline = losses(5, 1)
        self.assertEqual(relation(losses(4, 2), baseline, "sensor"), "mixed")
        self.assertEqual(relation(losses(5, 0), baseline, "sensor"), "fixed")
        self.assertEqual(relation(losses(6, 1), baseline, "sensor"), "daily")
        self.assertEqual(relation(losses(5, 1), baseline, "sensor"), "equal")
        for candidate in (losses(3, rescue=1), losses(0, plasma=1)):
            self.assertTrue(meets(candidate, baseline, "sensor"))
            self.assertFalse(meets(candidate, baseline, "guarded"))
        self.assertTrue(meets(losses(4, day=2), baseline, "guarded"))
        self.assertFalse(meets(losses(4, day=2), baseline, "daily"))
        self.assertFalse(meets(losses(4, 1, 1), baseline, "sensor"))

    def test_open_never_becomes_zero(self):
        poor, target = losses(2), losses(1)
        def trial(x, y, edits):
            return bounds(x, y, edits, target, "sensor")
        reference = trial(poor, target, 2)
        self.assertEqual(reference, Bound("bounded", 1, 2))
        self.assertEqual(classify(trial(poor, target, 1), reference), "overlap")
        self.assertEqual(classify(trial(target, poor, 3), reference), "fewer")
        self.assertEqual(classify(trial(poor, poor, 1), reference), "open")
        self.assertEqual(classify(trial(poor, poor, 0), reference), "impossible")
        self.assertEqual(classify(trial(poor, target, 2), trial(target, target, 0)), "more")
        self.assertEqual(classify(trial(poor, target, 1), trial(poor, target, 1)), "equal")
        self.assertRaises(ValueError, trial, poor, target, 0)
        self.assertRaises(ValueError, trial, poor, target, 4)

    def test_every_day_triggers_subject_to_cooldown(self):
        # If every unlocked day would change the profile, each nonadjacent subset is realizable.
        classes = [Branch(e, FULL & ~(e << 1), e, losses(abs(1-e.bit_count()))) for e in POSSIBLE]
        self.assertEqual(len(classes), 13)
        mapping = partition(classes)
        self.assertEqual(len(mapping), 32)
        for mask in MASKS:
            e = 0
            for i in range(5):
                if mask & (1 << i) and not (e << 1) & (1 << i):
                    e |= 1 << i
            self.assertEqual(mapping[mask].executed, e)
        for lens in LENSES:
            bound, mask, n, k = minimum(classes, losses(), lens)
            self.assertEqual((bound, mask, k), (Bound("exact", 1, 1), 1, 5))
            self.assertEqual(n, 9)
        self.assertRaises(ValueError, partition, classes[:-1])
        self.assertRaises(ValueError, partition, [classes[0], classes[0]])
        self.assertRaises(ValueError, Branch, 3, 3, 3, losses())
        self.assertRaises(ValueError, Branch, 1, 3, 1, losses())
        self.assertRaises(ValueError, Branch, 1, 1, 1, (0,)*24)

    def test_skip_all_and_impossible(self):
        quiet = [Branch(31, 0, 0, losses(1))]
        self.assertEqual(minimum(quiet, losses(2), "sensor"), (Bound("zero", 0, 0), 0, 32, 1))
        self.assertEqual(minimum(quiet, losses(), "sensor"), (Bound("impossible", None, None), None, 0, 0))
