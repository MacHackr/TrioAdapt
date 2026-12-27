from unittest import TestCase

import numpy as np
from sklearn.ensemble import RandomForestRegressor

from meal_forest import burdens, predict, targets, transfer, swift


class TransferTests(TestCase):
    def test_contrasts_and_severity_counts(self):
        # valid, O, L, V, H, Om, Lm, Vm, Hm, R
        low = [60, 2, 2, 1, 0, 3, 3, 1, 0, 1]
        high = [60, 4, 0, 0, 2, 6, 0, 0, 3, 0]
        self.assertEqual(burdens(low), (5, 17))
        self.assertEqual(burdens(high), (15, 0))
        self.assertEqual(targets([low, low, high, high]), [0, 0, 10, -51, 10, -51])
        self.assertRaises(ValueError, targets, [low, high])
        self.assertRaises(ValueError, targets, [low, low, high, [59, *high[1:]]])
        self.assertRaises(ValueError, burdens, [60, 3, 2, 1, 2, 0, 0, 0, 0, 0])

    def test_traversal_and_invalid_tree(self):
        x = np.array([[-2], [-1], [1]], dtype=np.int32)
        valid = [[0, -1, 1, 2], [1]*6, [2]*6]
        terminals, values = predict(valid, x)
        np.testing.assert_array_equal(terminals, [1, 1, 2])
        np.testing.assert_array_equal(values, [[1]*6, [1]*6, [2]*6])
        for bad in ([1, 0, 1, 2], [0, 0, 0, 1], [0, 0, 1, 3], [0, 0, 1]):
            self.assertRaises(ValueError, predict, [bad, *valid[1:]], x)

    def test_integer_export_at_thresholds_and_negative_values(self):
        x = np.array([[i, i % 4, i+1] for i in range(-50, 50)])
        # Only a synthetic numerical fixture. No study cases enter the transfer test.
        y = np.array([[n, n**2, 0, -n, -(n % 3), 9] for n in range(100)])
        model = RandomForestRegressor(n_estimators=5, max_depth=5, random_state=5, n_jobs=1).fit(x, y)
        table, sums, report = transfer(model, x)
        self.assertEqual(sums.shape, (100, 6))
        self.assertEqual(report["checked_leaves"], 500)
        self.assertLessEqual(report["max_rounding_error"], .0005001)
        source = swift([table, table]).decode()
        self.assertIn("extension TrioAdapt.MealForest", source)
        self.assertNotIn("nan", source.lower())
        self.assertRaises(ValueError, predict, [[0, 0, 1, 3], [0]*6, [1]*6], x)
