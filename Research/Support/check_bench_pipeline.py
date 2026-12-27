"""Exercise the existing application methods with gated queues, in-process doubles and no device APIs.

Run only as a stand-alone process. All Swift code is built against the portable simulation package.
"""
from __future__ import annotations

import argparse

from check_sensor_pipeline import APS, SUPPORT, exactly, fixture as intake_fixture, member, run


def between(text, begin, end):
    if text.count(begin) != 1 or text.count(end) != 1 or text.index(begin) >= text.index(end):
        raise ValueError(f"Unclear source boundary {begin!r}")
    return text[text.index(begin):text.index(end)]


def fixture():
    # Keep the same minimal history and local storage dependencies as the time-series test.
    base = intake_fixture()
    if base.count("private final class Intake {") != 1:
        raise ValueError("Check local storage harness")
    prefix = base.split("private final class Intake {", 1)[0]
    services = between(base, "    func startBackgroundTask(", "    // The test substitutes only the runtime")
    intake = (APS / "FetchGlucoseManager.swift").read_text()
    plugin = (APS / "CGM/PluginSource.swift").read_text()
    devices = (APS / "DeviceDataManager.swift").read_text()
    aps = (APS / "APSManager.swift").read_text()
    driver = (APS / "Devices/BenchDeviceReadiness.swift").read_text()
    body = (SUPPORT / "SensorHarness/RoundTrip.swift.in").read_text()
    # No substitutions inside the app members. In particular sample(), request(),
    # confirm(), and advance() use the same local static BenchRuntime instance.
    pieces = {
        "SERVICES": services,
        "OWNER": member(plugin, "    private func activeOwner(of manager:"),
        "RECEIPT": member(plugin, "    func cgmManager(_ manager: CGMManager, hasNew readingResult:"),
        "PASSAGE": member(intake.split("final class BaseFetchGlucoseManager:")[1],
                          "    func newGlucoseFromCgmManager("),
        "INTAKE": member(intake, "    private func glucoseStoreAndHeartDecision("),
        "SENSOR": member(intake, "    private func readiness(afterStorageFor source:"),
        "READINESS": exactly(driver, "import LoopKit\n", ""),
        "REFRESH": member(devices, "    func refreshForBench(_ ticket: TrioAdapt.BenchLink.Probe) {"),
        "ELIGIBLE": member(devices, "    static func eligibleForBench(_ status:"),
        "SUBSCRIBE": between(aps, "        deviceDataManager.recommendsLoop\n", "        deviceDataManager.errorSubject\n"),
        "LOOP": member(aps, "    private func loop(_ ticket: TrioAdapt.BenchLink.Probe) {"),
    }
    for key, value in pieces.items():
        body = exactly(body, "// INSERT_" + key, value)
    result = prefix + body
    imports = [line.strip() for line in result.splitlines() if "import " in line]
    if imports != ["import Foundation", "@testable import Trio"] or "// INSERT_" in result:
        raise ValueError("Fixture must depend only on portable code and Foundation")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-c", "--configuration", choices=["debug", "release"], default="release")
    run(parser.parse_args().configuration, render=fixture, additional=("BenchRuntime",))
