"""Static regression checks for application-level separation. This is not a driver audit."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "Trio/Sources"
TARGETS = ("Trio", "Model", "Trio Watch App", "Trio Watch App Extension", "Trio Watch Complication", "LiveActivity")
ENDPOINTS = (
    r"\.\s*(?:enactTempBasal|syncDeliveryLimits|syncBasalRateSchedule|suspendDelivery|resumeDelivery)\b",
    r"\.\s*setBLEHeartbeatRequest\b",
    r"\.\s*enactBolus\s*\(\s*(?!\s*amount\s*:)[^\s]",
    r"\.\s*cancelBolus\s*(?:\{|\(\s*completion\s*:)",
    r"\b(?:pump|pumpManager)\??\s*\.\s*(?:cancelBolus|enactBolus)\b",
)
BOUNDARY = (
    "PumpManager", "DoseEntry", "DoseStore", "CoreData", "NotificationCenter",
    "UserDefaults", "HealthKit", "Combine", "NSManagedObject", "URLSession", "FileStorage",
    "SettingsManager", "DeterminationStorage", "Nightscout", "AppIntent", "Swinject",
)
MEAL_STATE = re.compile(r"\b(?:MealPolicy|MealLevel|MealMemory|MealCoordinator|MealForest|ProfileMeals)\b")
DEVICE_SIDE = {"BenchLink.swift", "BenchRuntime.swift", "BenchDiagnostic.swift", "BenchReadiness.swift", "BenchReading.swift"}
DEVICE_VIEWS = {"TrioAdaptDevices.swift", "TrioAdaptDiagnostic.swift", "TrioAdaptTiming.swift"}
SYNTHETIC_ONLY = re.compile(
    r"\b(?:ForecastPool|PoolObserver|PoolController|PoolStudy|PoolComparison|"
    r"ForecastBands|BandController|BandStudy|BandComparison|"
    r"TrioAdaptPoolRun|TrioAdaptBandRun|TrioAdaptComparisonRun|TrioAdaptSupplement|RegimeController|RegimeTracker|"
    r"RegimePosterior|RegimeEvidence|ReviewSensitivity|ClockAgreement|StableContrast|VirtualWorld)\b"
)
DEVICE_LINKS = re.compile(
    r"\b(?:BenchLink|BenchRuntime|BenchReadiness|BenchDiagnostic|BenchDeviceReadiness|BenchReading|"
    r"ensureCurrentPumpData|refreshForBench|BenchSensorIntake)\b"
)
LOCAL_ONLY = {"BenchDiagnostic.swift", "TrioAdaptDiagnostic.swift", "BenchReading.swift"}
MANAGER = SOURCES / "APS/DeviceDataManager.swift"
FETCHER = SOURCES / "APS/FetchGlucoseManager.swift"
ACTIVE_READ = re.compile(r"\.\s*ensureCurrentPumpData\b")
DEVICE_ACCESS = re.compile(
    r"\b(?:shared|resolver|BenchRuntime|PumpManager|DeviceDataManager|FetchGlucoseManager|"
    r"NotificationCenter|URLSession|CoreBluetooth|LoopKit|MockKit|Swinject)\b"
)


def code(text):
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.DOTALL)


TELEMETRY = SOURCES / "Services/Telemetry/TelemetryClient.swift"
SERVICES = SOURCES / "Assemblies/ServiceAssembly.swift"
LEGACY_HEALTH = SOURCES / "Services/HealthKit/HealthKitManager.swift"
BLOCKED_REPORTING = re.compile(
    r"\b(?:registerForRemoteNotifications|FirebaseApp|Crashlytics|FirebaseCrashlytics|FirebaseCore)\b"
    r"|\bTelemetryClient\s*\.\s*shared\b"
)


def health_leak(path, text):
    """Keep the original store implementation dormant and its UI unreachable."""
    if path == LEGACY_HEALTH:
        return "HKHealthStore(" in text or text.count("BaseHealthKitManager") != 1
    if re.search(r"\b(?:HKHealthStore|BaseHealthKitManager)\b|\bAppleHealthKit\s*\.\s*RootView\b", text):
        return True
    registrations = re.findall(r"\bregister\s*\(\s*HealthKitManager\s*\.\s*self\b", text)
    if path != SERVICES:
        return bool(registrations)
    if len(registrations) != 1 or "container.register(HealthKitManager.self) { _ in BenchHealthService() }" not in text:
        return True
    service = text.partition("final class BenchHealthService: HealthKitManager {")[2].partition("\n}")[0]
    lines = [line.strip() for line in service.splitlines() if line.strip()]
    # No stored properties apart from the denial flag, and no effectful bodies.
    return (len(lines) != 10 or lines[0] != "let hasGrantedFullWritePermissions = false" or
            any(not re.fullmatch(r"func \w+\([^(){}]*\)(?: async)?(?: throws)? (?:-> Bool \{ false \}|\{\})",
                                 line) for line in lines[1:]))


def reporting_leak(path, text):
    """Keep the original request builders testable without a registration or transport endpoint."""
    if BLOCKED_REPORTING.search(text):
        return True
    if path != TELEMETRY:
        return bool(re.search(r"\bTelemetryAttestor\s*\.\s*shared\b", text))
    if "private static var baseURL: URL? { nil }" not in text or "telemetryDebugServerURL" in text:
        return True
    for name in ("scheduleRecurring", "checkAndSendIfOverdue", "checkAndSendIfOverdueInBackground",
                 "maybeSend", "sendIfOverdue", "sendAnonymous", "send"):
        headers = re.findall(r"\bfunc\s+" + name + r"\s*\([^{]*\{(\s*[^\n]+)", text)
        if len(headers) != 1 or not re.fullmatch(r"\s*guard Self\.baseURL != nil else \{ return(?: false)? \}",
                                                headers[0].rstrip()):
            return True
    return False


def simulation_leak(path, text):
    """Source tripwire in both directions. The original, isolated TA-01 shadow is separate."""
    if not SYNTHETIC_ONLY.search(text):
        return False
    internal = (SOURCES / "APS/TrioAdapt") in path.parents
    views = (SOURCES / "Modules/TrioAdapt") in path.parents
    return (not (internal or views) or path.name in DEVICE_SIDE | DEVICE_VIEWS
            or bool(DEVICE_LINKS.search(text)))


def scoped_plugin(plugin, fetch):
    """Keep the original callback epoch through dispatch, decoding and local storage."""
    receiver = " ".join(code(plugin).split())
    store = " ".join(code(fetch).split())
    pieces = (
        "func cgmManager(_ manager: CGMManager, hasNew readingResult: CGMReadingResult) { "
        "let token = TrioAdapt.BenchRuntime.shared.intake(from: .plugin) "
        "guard activeOwner(of: manager) != nil else { return } processQueue.async { [weak self] in "
        "guard let self, self.activeOwner(of: manager) != nil else { return }",
        "if TrioAdapt.BenchReadiness.sensor(manager) != .ready { TrioAdapt.BenchRuntime.shared.stop(.sensor) }",
        "case .unreliableData, .error: TrioAdapt.BenchRuntime.shared.rejectReading(token)",
        "if samples.contains(where: { $0.wasUserEntered || $0.isDisplayOnly }) { "
        "TrioAdapt.BenchRuntime.shared.rejectReading(token) }",
        "newGlucoseFromCgmManager(newGlucose: glucose, benchIntake: token)",
    )
    remaining = receiver
    for piece in pieces:
        _, found, remaining = remaining.partition(piece)
        if not found:
            return False
    return (receiver.count("intake(from: .plugin)") == 1
            and receiver.count("newGlucoseFromCgmManager(") == 1
            and "intake(from: .plugin)" not in store
            and "let token = local && benchIntake?.source == .plugin ? benchIntake : nil "
                "glucoseStoreAndHeartLock.wait() let syncDate = glucoseStorage.syncDate() Task { do { "
                "try await glucoseStoreAndHeartDecision( syncDate: syncDate, glucose: newGlucose, benchIntake: token )"
                in store)


def scoped_sensor_input(text):
    """Keep persistence spacing separate. Never notify before writes and admission succeed."""
    source = " ".join(code(text).split())
    clauses = (
        "let newGlucose = overcalibrate(entries: glucose.filter { $0.sgv != nil })",
        "var backfillSucceeded = true",
        "try await glucoseStorage.backfillGlucose(backfillGlucose) } catch { backfillSucceeded = false",
        "filteredByDate = newGlucose.filter { $0.dateString > syncDate }",
        "filtered = glucoseStorage.filterTooFrequentGlucose(filteredByDate, at: syncDate)",
        "if filtered.isNotEmpty {",
        "try await glucoseStorage.storeGlucose(filtered)",
        "await applyGlucoseSmoothing(context: smoothingContext) } } if let benchIntake,",
        r"let latest = TrioAdapt.BenchReading(newGlucose, after: syncDate, time: \.dateString, glucose: \.sgv)",
        "let state = backfillSucceeded ? readiness(afterStorageFor: benchIntake.source) : .unavailable",
        "if let ticket = TrioAdapt.BenchRuntime.shared.sample( benchIntake, value: latest.value, measured: latest.measured, "
        "readiness: state ) { deviceDataManager.refreshForBench(ticket) }",
        "case .simulator: return cgmGlucoseSourceType == .simulator && glucoseSource is GlucoseSimulatorSource",
        "case .plugin: guard cgmGlucoseSourceType == .plugin, let plugin = glucoseSource as? PluginSource,",
        "let sensor = cgmManager, plugin.cgmManager === sensor else { return .missing } return .sensor(sensor)",
    )
    body = source
    for clause in clauses:
        _, found, body = body.partition(clause)
        if not found:
            return False
    return (source.count("deviceDataManager.refreshForBench(") == 1
            and source.count("BenchRuntime.shared.sample(") == 1
            and source.count("TrioAdapt.BenchReading(") == 1
            and source.count("backfillSucceeded = true") == 1
            and "guard filtered.isNotEmpty" not in source)


def scoped_status_read(text):
    """Source tripwire. One explicit preflight after the local sample, one confirmation before dispatch."""
    normalized = " ".join(code(text).split())
    before, found, rest = normalized.partition("func refreshForBench(_ ticket: TrioAdapt.BenchLink.Probe) {")
    body, end, after = rest.partition("static func eligibleForBench(")
    if not found or not end or ACTIVE_READ.search(before + after) or len(ACTIVE_READ.findall(body)) != 1:
        return False
    clauses = (
        "let runtime = TrioAdapt.BenchRuntime.shared",
        "guard runtime.request(ticket) else { return }",
        "guard let pumpManager = self.pumpManager else { runtime.reject(ticket, reason: .missingPump)",
        "guard TrioAdapt.BenchReadiness.pump(pumpManager) == .ready else { runtime.reject(ticket, reason: .unavailable)",
        "guard self.pumpManager === pumpManager, runtime.awaiting(ticket) else { return }",
        "pumpManager.ensureCurrentPumpData",
        "self?.processQueue.async { [weak self, weak pumpManager] in",
        "guard let self, let pumpManager, self.pumpManager === pumpManager, runtime.awaiting(ticket) else { return }",
        "let ready = runtime.confirm(",
        "synchronized: lastSync, reliable: TrioAdapt.BenchReadiness.pump(pumpManager) == .ready",
        "if ready { self.recommendsLoop.send(ticket) }",
    )
    for clause in clauses:
        _, found, body = body.partition(clause)
        if not found:
            return False
    return (normalized.count("recommendsLoop.send(") == 1
            and normalized.count("runtime.request(") == 1
            and normalized.count("PassthroughSubject<TrioAdapt.BenchLink.Probe, Never>") == 2)


def scoped_aps(text):
    """Only the bound event may reach APS, including after a queue stall or restart."""
    body = " ".join(code(text).split())
    clauses = (
        "deviceDataManager.recommendsLoop .receive(on: processQueue)",
        ".sink { [weak self] ticket in self?.loop(ticket) }",
        "private func loop(_ ticket: TrioAdapt.BenchLink.Probe) { TrioAdapt.BenchRuntime.shared.advance(ticket) }",
    )
    if any(clause not in body for clause in clauses):
        return False
    return (len(re.findall(r"\bloop\s*\(", body)) == 2
            and len(re.findall(r"\.\s*advance\s*\(", body)) == 1
            and ".heartbeat(" not in body and ".refreshForBench(" not in body)


def check():
    failures = []
    count = 0
    for target in TARGETS:
        for path in (ROOT / target).rglob("*.swift"):
            count += 1
            text = code(path.read_text())
            if reporting_leak(path, text):
                failures.append(f"{path}: unexpected remote registration or diagnostic reporting path")
            if health_leak(path, text):
                failures.append(f"{path}: unexpected Health store registration, UI or implementation")
            if simulation_leak(path, text):
                failures.append(f"{path}: synthetic-only model outside its display or mixed with device inputs")
            if path.name in LOCAL_ONLY and DEVICE_ACCESS.search(text):
                failures.append(f"{path}: local signal exercise accesses shared infrastructure")
            if path != MANAGER and ACTIVE_READ.search(text):
                failures.append(f"{path}: status poll outside the session gate")
            for pattern in ENDPOINTS:
                if match := re.search(pattern, text):
                    failures.append(f"{path}: review pump command at offset {match.start()}")
            if (SOURCES / "APS/TrioAdapt") in path.parents:
                if path.name in DEVICE_SIDE and (MEAL_STATE.search(text) or re.search(r"\bVirtualWorld\b", text)):
                    failures.append(f"{path}: simulation-only coordination in device input path")
                if re.search(r"\bimport\s+(?!(?:Foundation|Observation)\b)", text):
                    failures.append(f"{path}: unexpected import")
                for word in BOUNDARY:
                    if re.search(r"\b" + word + r"\b", text):
                        failures.append(f"{path}: unexpected {word}")
            elif re.search(r"\bBenchDecision\b", text) or MEAL_STATE.search(text):
                failures.append(f"{path}: virtual output escapes the isolated module")
    if not scoped_aps((SOURCES / "APS/APSManager.swift").read_text()):
        failures.append("Expected only the bound pump notification to advance APS")
    for path in (SOURCES / "Modules/Home").rglob("*.swift"):
        if re.search(r"\.\s*(?:refreshForBench|heartbeatNow|heartbeat|runLoop|forceLoop)\s*\(", code(path.read_text())):
            failures.append(f"{path}: UI gesture cannot trigger a timing read")
    if not scoped_sensor_input(FETCHER.read_text()):
        failures.append("Expected one post-storage admission check before the device status request")
    if not scoped_plugin((SOURCES / "APS/CGM/PluginSource.swift").read_text(), FETCHER.read_text()):
        failures.append("Expected CGM callback to retain its original timing session before dispatch")
    if not scoped_status_read(MANAGER.read_text()):
        failures.append("Expected one session-gated status query before the APS notification")
    required = {
        "APS/DeviceDataManager.swift": ["var automaticDosingEnabled: Bool { false }",
                                        "completion(TrioAdapt.BenchRestriction.noDelivery)",
                                        "func pumpManagerMustProvideBLEHeartbeat(_: PumpManager) -> Bool { false }"],
        "APS/Devices/BenchDeviceReadiness.swift": [
            "onboarded: connection.isOnboarded", "signalLoss: connection.inSignalLoss",
            "inoperable: connection.isInoperable", "connection.applying(manager.cgmManagerStatus)",
            "connection.pumpStatus(stable: BaseDeviceDataManager.eligibleForBench(manager.status))",
            "valid: status.hasValidSensorSession", "warming: status.inSensorWarmup",
            "inoperable: status.isInoperable",
        ],
        "APS/FetchGlucoseManager.swift": ["TrioAdapt.BenchRuntime.shared.sample(",
                                         "intake(from: .simulator)"],
        "APS/CGM/PluginSource.swift": ["TrioAdapt.BenchReadiness.sensor(manager) != .ready",
                                     "TrioAdapt.BenchReadiness.ready.applying(status) != .ready",
                                     "activeSource === self", "owner.cgmManager === manager",
                                     "self.activeOwner(of: manager)", "self.activeOwner(of: cgmManager)",
                                     "owner.deleteGlucoseSource()",
                                     "event.type == .sensorStart || event.type == .sensorEnd",
                                     "event.type == .transmitterStart || event.type == .transmitterEnd",
                                     "$0.wasUserEntered || $0.isDisplayOnly",
                                     "TrioAdapt.BenchRuntime.shared.stop(.changed)"],
        "Modules/TrioAdapt/TrioAdaptDevices.swift": ["if !ready { runtime.stop(.unavailable) }",
                                                    "sensorState = cgm?.glucoseSource is PluginSource ? .sensor(cgm?.cgmManager) : .missing",
                                                    "pumpState: .pump(pump)", "AdaptDiagnosticCard()"],
        "Modules/TrioAdapt/TrioAdaptDiagnostic.swift": ["let latest = Demo.run()"],
        "APS/TrioAdapt/Bench/BenchDiagnostic.swift": ["private var link = BenchLink()"],
        "Application/TrioApp.swift": ["TrioAdapt.BenchRuntime.shared.stop(.interrupted)"],
        "APS/APSManager.swift": ["TrioAdapt.BenchRuntime.shared.advance(ticket)",
                                 "completion?(.failed(message: restriction.localizedDescription, error: restriction))",
                                 "callback?(false, TrioAdapt.BenchRestriction.noDelivery.localizedDescription)"],
        "Application/AppDelegate.swift": ["completionHandler(.noData)"],
        "Shortcuts/Bolus/BolusIntentRequest.swift": ["TrioAdapt.BenchRestriction.noDelivery.localizedDescription"],
    }
    for path, clauses in required.items():
        text = code((SOURCES / path).read_text())
        for clause in clauses:
            if clause not in text:
                failures.append(f"{path}: missing {clause}")
    config = (ROOT / "Config.xcconfig").read_text().split("#include?")[-1]
    for line in ("APP_DISPLAY_NAME = TrioAdapt", "APP_ICON = trioAdapt", "APP_URL_SCHEME = TrioAdaptBench",
                 "BUNDLE_IDENTIFIER = org.nightscout.$(DEVELOPMENT_TEAM).trioadapt.bench",
                 "TRIO_APP_GROUP_ID = group.org.nightscout.$(DEVELOPMENT_TEAM).trioadapt.bench"):
        if line not in config.splitlines():
            failures.append("Unverified build identity: " + line)
    if failures:
        sys.exit("\n".join(failures))
    print(f"Checked {count} application Swift files, command boundaries and isolated build defaults.")


if __name__ == "__main__":
    check()
