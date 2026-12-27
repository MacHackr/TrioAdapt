"""Static regression checks for application-level separation. This is not a driver audit."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "Trio/Sources"
TARGETS = ("Trio", "Model", "Trio Watch App", "Trio Watch App Extension", "Trio Watch Complication", "LiveActivity")
ENDPOINTS = (
    r"\.\s*(?:enactTempBasal|syncDeliveryLimits|syncBasalRateSchedule|suspendDelivery|resumeDelivery)\b",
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
DEVICE_SIDE = {"BenchLink.swift", "BenchRuntime.swift", "BenchDiagnostic.swift"}
LOCAL_ONLY = {"BenchDiagnostic.swift", "TrioAdaptDiagnostic.swift"}
DEVICE_ACCESS = re.compile(
    r"\b(?:shared|resolver|BenchRuntime|PumpManager|DeviceDataManager|FetchGlucoseManager|"
    r"NotificationCenter|URLSession|CoreBluetooth|LoopKit|MockKit|Swinject)\b"
)


def code(text):
    return re.sub(r"//[^\n]*|/\*.*?\*/", "", text, flags=re.DOTALL)


def check():
    failures = []
    count = 0
    for target in TARGETS:
        for path in (ROOT / target).rglob("*.swift"):
            count += 1
            text = code(path.read_text())
            if path.name in LOCAL_ONLY and DEVICE_ACCESS.search(text):
                failures.append(f"{path}: local signal exercise accesses shared infrastructure")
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
    required = {
        "APS/DeviceDataManager.swift": ["var automaticDosingEnabled: Bool { false }",
                                        "completion(TrioAdapt.BenchRestriction.noDelivery)",
                                        "TrioAdapt.BenchRuntime.shared.request()",
                                        "self?.processQueue.async { [weak self, weak pumpManager] in",
                                        "self.pumpManager === pumpManager",
                                        "synchronized: lastSync, reliable: Self.eligibleForBench(pumpManager.status)"],
        "APS/FetchGlucoseManager.swift": ["TrioAdapt.BenchRuntime.shared.sample(",
                                         "intake(from: .simulator)", "intake(from: .plugin)"],
        "APS/CGM/PluginSource.swift": ["activeSource === self", "self.glucoseManager?.cgmManager === manager",
                                     "event.type == .sensorStart || event.type == .sensorEnd",
                                     "event.type == .transmitterStart || event.type == .transmitterEnd",
                                     "$0.wasUserEntered || $0.isDisplayOnly",
                                     "TrioAdapt.BenchRuntime.shared.stop(.changed)"],
        "Modules/TrioAdapt/TrioAdaptDevices.swift": ["if !ready { runtime.stop(.unavailable) }",
                                                    "AdaptDiagnosticCard()"],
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
