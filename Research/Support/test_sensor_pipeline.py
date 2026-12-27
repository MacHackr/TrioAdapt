"""Verify the intake fixture's extraction rules before invoking the Swift toolchain."""
import unittest

from check_sensor_pipeline import APS, fixture, member, exactly


class IntakeExtractionTests(unittest.TestCase):
    def test_exact_intake_member_with_one_substitution(self):
        actual = fixture()
        source = (APS / "FetchGlucoseManager.swift").read_text()
        expected = source.split("    private func glucoseStoreAndHeartDecision(", 1)[1]
        expected = expected.split("    private func readiness(afterStorageFor", 1)[0].rstrip()
        recovered = actual.split("    private func glucoseStoreAndHeartDecision(", 1)[1]
        recovered = recovered.split("    func deliver(", 1)[0].rstrip()
        self.assertEqual(expected, exactly(recovered, "self.sample(", "TrioAdapt.BenchRuntime.shared.sample("))
        self.assertNotIn("BenchRuntime.shared", actual)
        self.assertNotIn("ensureCurrentPumpData", actual)
        self.assertNotIn("// INSERT_", actual)

    def test_method_and_threshold_are_taken_from_the_reference_file(self):
        source = (APS / "Storage/GlucoseStorage.swift").read_text()
        original = source.split("    func filterTooFrequentGlucose(_ glucose: [BloodGlucose], at date:", 1)[1]
        original = original.split("    func fetchLatestGlucose(", 1)[0].rstrip()
        rendered = fixture()
        self.assertIn(original, rendered)
        self.assertIn("static let filterTime: TimeInterval = 3.5 * 60", rendered)

    def test_ambiguous_source_is_rejected(self):
        for text in ("unrelated", "let x\n    }\nlet x\n    }\n"):
            with self.assertRaises(ValueError):
                member(text, "let x")
        with self.assertRaises(ValueError):
            exactly("ticket ticket", "ticket", "replacement")
        with self.assertRaises(ValueError):
            member("let x", "let x")
