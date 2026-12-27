"""Mutation checks for the command tripwire. No drivers or device calls."""
import re
import unittest

from check_isolation import DEVICE_ACCESS, ENDPOINTS, MEAL_STATE, code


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

    def test_local_diagnostic_does_not_open_a_device_session(self):
        for example in ("import LoopKit", "BenchRuntime.shared.begin()", "resolver.resolve(manager)",
                        "manager.shared.start()", "URLSession()", "import CoreBluetooth"):
            self.assertTrue(DEVICE_ACCESS.search(code(example)))
        self.assertFalse(DEVICE_ACCESS.search(code("// no shared state\nlet temporary = BenchLink()")))

    def test_synthetic_meal_state_is_private_to_the_experiment(self):
        for symbol in ("MealPolicy", "MealLevel", "ProfileMeals", "MealCoordinator", "MealForest", "MealMemory"):
            self.assertTrue(MEAL_STATE.search(code("let item = TrioAdapt." + symbol + "()")))
        self.assertFalse(MEAL_STATE.search(code("// MealPolicy\nlet meal = simulatedMealLevel")))


if __name__ == "__main__":
    unittest.main()
