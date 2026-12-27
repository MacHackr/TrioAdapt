"""Mutation checks for the command tripwire. No drivers or device calls."""
import re
import unittest

from check_isolation import (ACTIVE_READ, DEVICE_ACCESS, DEVICE_SIDE, DEVICE_VIEWS, ENDPOINTS, FETCHER,
                             MANAGER, MEAL_STATE, SOURCES, code, scoped_aps, scoped_plugin, scoped_sensor_input,
                             scoped_status_read, simulation_leak, TELEMETRY, reporting_leak, SERVICES, health_leak)


class BoundaryTests(unittest.TestCase):
    def test_plugin_session_must_precede_dispatch(self):
        plugin = (SOURCES / "APS/CGM/PluginSource.swift").read_text()
        fetch = FETCHER.read_text()
        self.assertTrue(scoped_plugin(plugin, fetch))
        take = "let token = TrioAdapt.BenchRuntime.shared.intake(from: .plugin)"
        for clause in (take, "rejectReading(token)", "newGlucose: glucose, benchIntake: token",
                       "guard activeOwner(of: manager) != nil else { return }"):
            self.assertFalse(scoped_plugin(plugin.replace(clause, "mutated"), fetch))
        for clause in ("benchIntake?.source == .plugin", "benchIntake: token", "glucoseStoreAndHeartLock.wait()"):
            self.assertFalse(scoped_plugin(plugin, fetch.replace(clause, "mutated")))
        self.assertFalse(scoped_plugin(plugin, fetch + "\n" + take))
        self.assertFalse(scoped_plugin(plugin + "\n" + take, fetch))

    def test_health_is_unavailable_even_after_registration_changes(self):
        service = code(SERVICES.read_text())
        self.assertFalse(health_leak(SERVICES, service))
        for old, new in (("BenchHealthService()", "OtherService()"), ("async {}", "async { send() }"),
                         ("{ false }", "{ true }"), ("let hasGrantedFullWritePermissions = false",
                                                    "let hasGrantedFullWritePermissions = true")):
            self.assertTrue(health_leak(SERVICES, service.replace(old, new, 1)))
        for line in ("HKHealthStore()", "BaseHealthKitManager (resolver: r)", "AppleHealthKit.RootView()",
                     "services.register(HealthKitManager.self) { _ in OtherService() }"):
            self.assertTrue(health_leak(SOURCES / "Application/TrioApp.swift", line))

    def test_registration_and_every_reporting_entry(self):
        client = code(TELEMETRY.read_text())
        self.assertFalse(reporting_leak(TELEMETRY, client))
        self.assertTrue(reporting_leak(TELEMETRY, client.replace("URL? { nil }", "URL? { storedURL }")))
        hits = list(re.finditer("guard Self.baseURL != nil else", client))
        self.assertEqual(len(hits), 7)
        for hit in hits:
            unguarded = client[:hit.start()] + "startNow() " + client[hit.start():]
            self.assertTrue(reporting_leak(TELEMETRY, unguarded))
        for line in ("UIApplication.shared.registerForRemoteNotifications()", "FirebaseApp.configure()",
                     "import FirebaseCrashlytics", "TelemetryClient.shared.scheduleRecurring()",
                     "TelemetryAttestor.shared.resetAttestState()"):
            self.assertTrue(reporting_leak(SOURCES / "Application/TrioApp.swift", line))

    def test_synthetic_forecasts_cannot_enter_the_device_path(self):
        internal = SOURCES / "APS/TrioAdapt"
        interface = SOURCES / "Modules/TrioAdapt"
        for name in ("ForecastPool", "PoolController", "PoolStudy", "PoolObserver", "PoolComparison",
                     "ForecastBands", "BandController", "BandStudy", "BandComparison", "RegimeController",
                     "RegimeTracker", "RegimePosterior", "RegimeEvidence", "ReviewSensitivity", "ClockAgreement",
                     "StableContrast", "VirtualWorld",
                     "TrioAdaptComparisonRun", "TrioAdaptSupplement"):
            reference = f"let sample = TrioAdapt.{name}"
            with self.subTest(name=name):
                self.assertTrue(simulation_leak(MANAGER, reference))
                self.assertTrue(simulation_leak(FETCHER, reference))
                for file in DEVICE_SIDE:
                    self.assertTrue(simulation_leak(internal / "Bench" / file, reference))
                for file in DEVICE_VIEWS:
                    self.assertTrue(simulation_leak(interface / file, reference))
                for path in (internal / "Control" / "Example.swift", interface / "Preview.swift"):
                    self.assertFalse(simulation_leak(path, reference))
                    self.assertFalse(simulation_leak(path, code(reference + " // BenchLink")))
                    self.assertTrue(simulation_leak(path, reference + "\nTrioAdapt.BenchRuntime.shared"))
                    self.assertTrue(simulation_leak(path, reference + "\nTrioAdapt.BenchReading"))
                    self.assertTrue(simulation_leak(path, reference + "\nmanager.refreshForBench(ticket)"))
        self.assertFalse(simulation_leak(internal / "Bench" / "BenchLink.swift",
                                         "private var shadow = PredictiveController(learning: true)"))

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

    def test_only_an_admitted_measurement_after_the_storage_step_notifies(self):
        source = FETCHER.read_text()
        self.assertTrue(scoped_sensor_input(source))
        for clause in ("try await glucoseStorage.storeGlucose(filtered)", "readiness(afterStorageFor: benchIntake.source)",
                       "if let ticket = TrioAdapt.BenchRuntime.shared.sample(", "readiness: state", "plugin.cgmManager === sensor",
                       "return .sensor(sensor)", "deviceDataManager.refreshForBench(ticket)"):
            with self.subTest(clause=clause):
                self.assertFalse(scoped_sensor_input(source.replace(clause, "mutated")))
        self.assertFalse(scoped_sensor_input(source + "\n deviceDataManager.refreshForBench(ticket)"))
        self.assertFalse(scoped_sensor_input(source + "\n TrioAdapt.BenchRuntime.shared.sample()"))

    def test_history_spacing_is_independent_of_the_volatile_sensor_clock(self):
        source = FETCHER.read_text()
        for clause, replacement in (
            ("BenchReading(newGlucose,", "BenchReading(filtered,"),
            ("after: syncDate,", "after: .distantPast,"),
            (r"glucose: \.sgv", r"glucose: \.mbg"),
            ("measured: latest.measured", "measured: Date()"),
            ("backfillSucceeded = false", "backfillSucceeded = true"),
            ("backfillSucceeded ? readiness", "true ? readiness"),
            ("filteredByDate, at: syncDate", "newGlucose, at: .distantPast"),
            ("if filtered.isNotEmpty", "guard filtered.isNotEmpty else { return }\n if filtered.isNotEmpty"),
            ("try await glucoseStorage.storeGlucose(filtered)", "try? await glucoseStorage.storeGlucose(filtered)"),
        ):
            with self.subTest(clause=clause):
                self.assertIn(clause, source)
                self.assertFalse(scoped_sensor_input(source.replace(clause, replacement)))

    def test_pump_query_scope(self):
        source = MANAGER.read_text()
        self.assertTrue(scoped_status_read(source))
        self.assertTrue(self.detected("pumpManager?.setBLEHeartbeatRequest(request)"))
        self.assertTrue(ACTIVE_READ.search(code("other?.\n  ensureCurrentPumpData(callback)")))
        for clause in ("guard runtime.request(ticket)", "runtime.awaiting(ticket)",
                       "guard TrioAdapt.BenchReadiness.pump(pumpManager) == .ready", "runtime.confirm(",
                       "reliable: TrioAdapt.BenchReadiness.pump(pumpManager) == .ready",
                       "if ready { self.recommendsLoop.send(ticket) }"):
            self.assertFalse(scoped_status_read(source.replace(clause, "mutated")))
        self.assertFalse(scoped_status_read(source + "\n other.ensureCurrentPumpData(callback)"))
        self.assertFalse(scoped_status_read("pump.ensureCurrentPumpData(callback)\n" + source))
        self.assertFalse(scoped_status_read(source + "\n self.recommendsLoop.send()"))

    def test_bound_aps_notification(self):
        source = (SOURCES / "APS/APSManager.swift").read_text()
        self.assertTrue(scoped_aps(source))
        for clause in ("deviceDataManager.recommendsLoop", "self?.loop(ticket)",
                       "private func loop(_ ticket: TrioAdapt.BenchLink.Probe)",
                       "TrioAdapt.BenchRuntime.shared.advance(ticket)"):
            with self.subTest(clause=clause):
                self.assertFalse(scoped_aps(source.replace(clause, "mutated")))
        for extra in ("self?.loop()", "loop(other)", "loop(ticket)", "runtime.advance(ticket)",
                      "BenchRuntime.shared.advance()", "deviceDataManager.heartbeat(date: Date())"):
            self.assertFalse(scoped_aps(source+"\n"+extra))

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
