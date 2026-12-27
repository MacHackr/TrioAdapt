import unittest

import numpy as np

from assignment_report import ARMS, FIELDS, estimates, unorient


class ReportTests(unittest.TestCase):
    def setUp(self):
        self.data = np.zeros((2,2,len(ARMS),len(FIELDS)),dtype=np.int64)
        self.data[:,0,1,[28,29]] = -1
        self.data[:,1,2,[28,29]] = -1
        self.data[:,1,1,0] = 4
        self.data[:,0,2,1] = 3

    def test_training_switch_and_test_only_scores(self):
        picks,tests,changes = estimates(self.data,(12,13),(33,34))
        self.assertEqual((len(picks),len(tests),len(changes)),(16,12,8))
        for row in picks:
            self.assertEqual(row["arm"], "combined" if row["held"] == 33 else "adapt")
            self.assertEqual(row["up_standard_edits"],0)
        self.assertTrue(all(x["changed"] and x["distinct"] == 2 for x in changes))
        for result in tests:
            self.assertFalse(result["main"])
            if result["held"] == "all":
                self.assertEqual(result["up_fixed_tir"],-8)
                self.assertEqual(result["up_fixed_tbr70"],6)
                self.assertEqual(result["pairs"],4)
                self.assertEqual(result["passed_times"],10)

    def test_duplicate_identity(self):
        self.assertRaises(ValueError,estimates,self.data,(1,1),(33,34))
        self.assertRaises(ValueError,estimates,self.data,(1,2),(33,33))
        self.assertRaises(ValueError,estimates,self.data,(1,2),(33,))

    def test_plain_direction(self):
        result = unorient([1]*45)
        for name,value in result.items():
            self.assertEqual(value,-1 if name.endswith("_tir") else 1)
        self.assertRaises(ValueError,unorient,[1]*44)


if __name__ == "__main__":
    unittest.main()
