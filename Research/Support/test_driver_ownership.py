import unittest

from check_driver_ownership import fixture
from check_sensor_pipeline import APS, member


class DriverOwnershipTests(unittest.TestCase):
    def test_exact_application_members(self):
        template = fixture()
        files = {
            "CGM/PluginSource.swift": ("private func activeOwner(of manager:", "func cgmManagerWantsDeletion(",
                                       "func cgmManagerDidUpdateState(",
                                       "func cgmManager(_ manager: CGMManager, didUpdate status:"),
            "DeviceDataManager.swift": ("func pumpManagerDidUpdateState(", "func pumpManagerWantsDeletion(",
                                        "func pumpManagerPumpWasReplaced(",
                                        "func pumpManager(_ manager: PumpManager, didAdjustPumpClockBy",
                                        "func pumpManager(_ manager: PumpManager, didError")
        }
        for path, names in files.items():
            body = (APS/path).read_text()
            for name in names:
                self.assertEqual(template.count(member(body, "    "+name)), 1, name)

    def test_only_local_doubles(self):
        template = fixture()
        for token in ("import LoopKit", "ensureCurrentPumpData", "import UIKit", "SENSOR_MEMBERS", "PUMP_MEMBERS"):
            self.assertNotIn(token, template)
        self.assertIn("private enum UserDefaults", template)
        self.assertIn("private enum TrioAdapt", template)

    def test_assignment_precedes_registration(self):
        code = (APS/"DeviceDataManager.swift").read_text()
        self.assertEqual(code.count("pumpManagerDelegate = self"), 1)
        assignment = code.index("var pumpManager: PumpManagerUI? {\n        didSet {")
        self.assertLess(assignment, code.index("pumpManagerDelegate = self"))
        self.assertNotIn("self.pumpManager =", member(code, "    func pumpManagerDidUpdateState(").replace("===", "is"))
