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
DEVICE_SIDE = {"BenchLink.swift", "BenchRuntime.swift", "BenchDiagnostic.swift", "BenchReadiness.swift"}
LOCAL_ONLY = {"BenchDiagnostic.swift", "TrioAdaptDiagnostic.swift"}
MANAGER = SOURCES / "APS/DeviceDataManager.swift"
FETCHER = SOURCES / "APS/FetchGlucoseManager.swift"
ACTIVE_READ = re.compile(r"\.\s*ensureCurrentPumpData\b")
DEVICE_ACCESS = re.compile(
    r"\b(?:shared|resolver|BenchRuntime|PumpManager|DeviceDataManager|FetchGlucoseManager|"
    r"NotificationCenter|URLSession|CoreBluetooth|LoopKit|MockKit|Swinject)\b"
)


def code(text):
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.DOTALL)


def scoped_sensor_input(text):
    """Only a successful post-storage admission may notify the device queue from this source."""
    source = " ".join(code(text).split())
    clauses = (
        "try await glucoseStorage.storeGlucose(filtered)",
        "if let benchIntake,",
        "let state = readiness(afterStorageFor: benchIntake.source)",
        "if TrioAdapt.BenchRuntime.shared.sample( benchIntake, value: value, measured: latest.dateString, "
        "readiness: state ) { deviceDataManager.heartbeat(date: Date()) }",
        "case .simulator: return cgmGlucoseSourceType == .simulator && glucoseSource is GlucoseSimulatorSource",
        "case .plugin: guard cgmGlucoseSourceType == .plugin, let plugin = glucoseSource as? PluginSource,",
        "let sensor = cgmManager, plugin.cgmManager === sensor else { return .missing } return .sensor(sensor)",
    )
    body = source
    for clause in clauses:
        _, found, body = body.partition(clause)
        if not found:
            return False
    return source.count("deviceDataManager.heartbeat(") == 1 and source.count("BenchRuntime.shared.sample(") == 1


def scoped_status_read(text):
    """Source tripwire. One explicit preflight in the heartbeat, one confirmation before dispatch."""
    normalized = " ".join(code(text).split())
    before, found, rest = normalized.partition("func heartbeat(date _: Date) {")
    body, end, after = rest.partition("static func eligibleForBench(")
    if not found or not end or ACTIVE_READ.search(before + after) or len(ACTIVE_READ.findall(body)) != 1:
        return False
    clauses = (
        "let runtime = TrioAdapt.BenchRuntime.shared",
        "guard let ticket = runtime.request() else { return }",
        "guard let pumpManager = self.pumpManager else { runtime.reject(ticket, reason: .missingPump)",
        "guard TrioAdapt.BenchReadiness.pump(pumpManager) == .ready else { runtime.reject(ticket, reason: .unavailable)",
        "guard self.pumpManager === pumpManager, runtime.awaiting(ticket) else { return }",
        "pumpManager.ensureCurrentPumpData",
        "self?.processQueue.async { [weak self, weak pumpManager] in",
        "guard let self, let pumpManager, self.pumpManager === pumpManager, runtime.awaiting(ticket) else { return }",
        "let ready = runtime.confirm(",
        "synchronized: lastSync, reliable: TrioAdapt.BenchReadiness.pump(pumpManager) == .ready",
        "if ready { self.recommendsLoop.send() }",
    )
    for clause in clauses:
        _, found, body = body.partition(clause)
        if not found:
            return False
    return normalized.count("recommendsLoop.send(") == 1


def check():
    failures = []
    count = 0
    for target in TARGETS:
        for path in (ROOT / target).rglob("*.swift"):
            count += 1
            text = code(path.read_text())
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
    if not scoped_sensor_input(FETCHER.read_text()):
        failures.append("Expected one post-storage admission check before the device heartbeat")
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
                                         "intake(from: .simulator)", "intake(from: .plugin)"],
        "APS/CGM/PluginSource.swift": ["TrioAdapt.BenchReadiness.sensor(manager) != .ready",
                                     "TrioAdapt.BenchReadiness.ready.applying(status) != .ready",
                                     "activeSource === self", "self.glucoseManager?.cgmManager === manager",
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
        "APS/APSManager.swift": ["TrioAdapt.BenchRuntime.shared.advance()",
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
