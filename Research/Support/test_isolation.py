"""Mutation checks for the command tripwire. No drivers or device calls."""
import re
import unittest

from check_isolation import ENDPOINTS, code


class BoundaryTests(unittest.TestCase):
    def detected(self, example):
        return any(re.search(p, code(example)) for p in ENDPOINTS)

    def test_driver_writes(self):
        for command in ("enactTempBasal", "suspendDelivery", "resumeDelivery", "syncBasalRateSchedule",
                        "syncDeliveryLimits", "enactBolus", "cancelBolus"):
            for name in ("pump", "pumpManager?", "manager"):
                args = "(decisionId: nil, units: amount)" if command != "cancelBolus" else " { result in }"
                call = name + "\n    ." + command + args
                with self.subTest(call=call):
                    self.assertTrue(self.detected(call))

    def test_callbacks_and_comments(self):
        self.assertFalse(self.detected("await apsManager.enactBolus(\n amount: value, isSMB: false)"))
        self.assertFalse(self.detected("state.cancelBolus()"))
        self.assertFalse(self.detected("// Avoid pump.enactTempBasal()"))
        self.assertTrue(self.detected("pump?.cancelBolus()"))


if __name__ == "__main__":
    unittest.main()
