from unittest import TestCase

from meal_memory import FEATURES, recover


def tape():
    rows = [dict(step=t, scale=1, cgm=171 if t <= 24 else 140, reported=0, rate=1.0, rescue=0,
                 factor=.912, uncertainty=.1) for t in range(121)]
    rows[0].update(cgm=93, reported=57)
    rows[39]["rate"] = 0
    rows[60].update(cgm=65, reported=84, rescue=15)
    rows[120].update(reported=65)
    return rows


class MealMemoryTests(TestCase):
    def test_same_fixture_as_swift(self):
        points = dict(recover(tape()[:61], {0: 2}))
        self.assertEqual(len(set(FEATURES)), 41)
        self.assertEqual(points[0][:6], [93, 57, 0, 1000, 0, -999])
        self.assertEqual(points[60][:14], [65, 84, 1, 912, 100, -75, 24, 65, 140, 136, 1, 0, 1, 1])
        self.assertEqual(points[60][22:], [1] + [57, 2, 171, 65, 137, 1, 1, 1, 65]*2)

    def test_future_and_current_level_cannot_change_prior_features(self):
        rows = tape()
        history = dict(recover(rows, {0: 2, 60: 1}))
        for t in range(61, 120):
            rows[t]["cgm"] = 55
        alternate = dict(recover(rows, {0: 2, 60: 3}))
        self.assertEqual(alternate[0], history[0])
        self.assertEqual(alternate[60], history[60])
        self.assertNotEqual(alternate[120], history[120])
        self.assertEqual(alternate[120][33], 2)

    def test_reset_and_validity(self):
        for accepted, missing in ((1, 6), (0, 7)):
            rows = tape()
            for i in range(1, missing+1):
                rows[i]["cgm"] = None
            self.assertEqual(dict(recover(rows[:61], {0: 2}))[60][22], accepted)
        rows = tape()
        rows[60].update(scale=1.1, cgm=None)
        features = dict(recover(rows[:61], {}))[60]
        self.assertEqual(features[3:7], [1000, 0, -999, 0])
        self.assertEqual(features[22], 0)
        rows[47]["step"] += 1
        self.assertRaises(ValueError, list, recover(rows, {}))
