"""Fail closed when the iPhone app stops matching the isolated callback test."""
import unittest

from check_bench_pipeline import APS, between, fixture


class BenchPipelineTests(unittest.TestCase):
    def test_device_methods_match_the_application(self):
        rendered = fixture()
        source = (APS / "DeviceDataManager.swift").read_text()
        refresh = between(source, "    func refreshForBench(_ ticket: TrioAdapt.BenchLink.Probe) {",
                          "    /// Only stable states have a meaningful timestamp")
        eligible = between(source, "    static func eligibleForBench(_ status:",
                           "    public func pumpManagerTypeByIdentifier(")
        self.assertIn(refresh.rstrip(), rendered)
        self.assertIn(eligible.rstrip(), rendered)
        stop = "if oldValue !== pumpManager { TrioAdapt.BenchRuntime.shared.stop(.changed) }"
        self.assertIn(stop, source)
        self.assertIn(stop, rendered)
        self.assertEqual(rendered.count("pumpManager.ensureCurrentPumpData {"), 1)

    def test_intake_after_storage_and_device_flags(self):
        rendered = fixture()
        source = (APS / "FetchGlucoseManager.swift").read_text()
        self.assertIn(between(source, "    private func glucoseStoreAndHeartDecision(",
                              "    private func readiness(afterStorageFor").rstrip(), rendered)
        self.assertIn(between(source, "    private func readiness(afterStorageFor",
                              "    func sourceInfo()").rstrip(), rendered)
        flags = (APS / "Devices/BenchDeviceReadiness.swift").read_text()
        self.assertIn(flags[flags.index("extension TrioAdapt.BenchReadiness {"):], rendered)
        self.assertIn("TrioAdapt.BenchRuntime.shared.sample(", rendered)
        self.assertNotIn("self.sample(", rendered)

    def test_trigger_and_aps_entry(self):
        rendered = fixture()
        source = (APS / "APSManager.swift").read_text()
        self.assertIn(between(source, "        deviceDataManager.recommendsLoop\n",
                              "        deviceDataManager.errorSubject\n"), rendered)
        self.assertIn(between(source, "    private func loop(_ ticket:", "    func determineBasalSync() async throws {").rstrip(), rendered)
        self.assertEqual(rendered.count("TrioAdapt.BenchRuntime.shared.advance(ticket)"), 1)

    def test_plugin_callback_and_storage_session(self):
        rendered = fixture()
        plugin = (APS / "CGM/PluginSource.swift").read_text()
        fetch = (APS / "FetchGlucoseManager.swift").read_text()
        self.assertIn(between(plugin, "    func cgmManager(_ manager: CGMManager, hasNew readingResult:",
                              "    func cgmManager(_ manager: LoopKit.CGMManager, hasNew events:").rstrip(), rendered)
        self.assertIn(between(fetch.split("final class BaseFetchGlucoseManager:")[1],
                              "    func newGlucoseFromCgmManager(", "    let cgmDisplayState =").rstrip(), rendered)
        self.assertEqual(rendered.count("BenchRuntime.shared.intake(from: .plugin)"), 1)
        self.assertEqual(rendered.count("BenchRuntime.shared.rejectReading(token)"), 2)

    def test_local_doubles_only(self):
        rendered = fixture()
        self.assertIn("enum LoopKit {", rendered)
        self.assertIn("class LocalPump: LocalManager, LoopKit.PumpManager", rendered)
        self.assertEqual([x.strip() for x in rendered.splitlines() if "import " in x],
                         ["import Foundation", "@testable import Trio"])
        for word in ("// INSERT_", "enactBolus", "setTempBasal", "enactTempBasal", "URLSession", "CBCentralManager"):
            self.assertNotIn(word, rendered)
        for text in ("ab", "abac", "ca", "acc"):
            with self.assertRaises(ValueError):
                between(text, "a", "c")
