from unittest import TestCase

from meal_forks import FIELDS, HORIZON, LENGTH, action, grid, matrix, outcome, rescue, zones


class ForkTests(TestCase):
    def test_strict_assignment_and_counts(self):
        cases = matrix()
        self.assertEqual(len(cases), 2016)
        self.assertEqual(len(set(cases)), len(cases))
        self.assertEqual(len(set(FIELDS)), len(FIELDS))
        self.assertEqual(len(FIELDS), 87)
        self.assertEqual(HORIZON, 60)
        for group in range(4):
            observed = [action(901, 9031+group, i) for i in range(LENGTH)]
            self.assertEqual(set(observed), {group} if group < 2 else {0, 1, 2, 3})
        self.assertRaises(ValueError, action, 301, 9031, 20)
        self.assertRaises(ValueError, action, 901, 9061, 20)
        self.assertRaises(ValueError, action, 901, 9031, LENGTH)

    def test_grid_and_strict_thresholds(self):
        self.assertEqual([grid(20, i) for i in range(4)], [20, 18, 15, 13])
        self.assertEqual(zones([70, 180, 53, 54, 69, 181, 250, 251]), [6, 3, 1, 1])
        self.assertRaises(ValueError, grid, 301, 1)
        self.assertRaises(ValueError, grid, 12, 4)

    def test_rescue_boundary_and_missing_data(self):
        state = (0, -6)
        for i, g in enumerate([55, None, 60, 60, 60, 60, 60, 60, 60, 60]):
            state = rescue(state, i, g, 15 if i in (3, 9) else 0)
        self.assertEqual(state, (0, 9))
        self.assertRaises(ValueError, rescue, (1, 9), 12, 60, 15)

    def test_factual_branch_starts_after_current_tick(self):
        branch = dict(level=1, mealTicks=18, cgm=[120]*60, plasma=[125.0]*60, rescue=[0]*60)
        rows = [dict(cgm=192, plasma=217., rescue=0)] + [dict(cgm=120, plasma=125., rescue=0)]*60
        self.assertEqual(outcome((0, -6), branch, 0, 20, 1, rows, True), [60]+[0]*9)
        branch["plasma"][59] = 62
        self.assertRaisesRegex(ValueError, "mismatch", outcome, (0, -6), branch, 0, 20, 1, rows, True)
        self.assertEqual(outcome((0, -6), branch, 0, 20, 1, rows, False)[6], 1)
        branch["cgm"][59] = None
        self.assertRaisesRegex(ValueError, "unpaired", outcome, (0, -6), branch, 0, 20, 1, rows, False)
        branch["cgm"].pop()
        self.assertRaises(ValueError, outcome, (0, -6), branch, 0, 20, 1, rows, False)
