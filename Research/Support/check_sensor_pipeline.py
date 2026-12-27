"""Run Trio's actual intake and history filter with a synthetic clock and minimal service doubles.

Use after Research/swift.sh test. This supplements the Apple-host test. It does not build the app.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path
import platform
import subprocess
import tempfile

SUPPORT = Path(__file__).resolve().parent
ROOT = SUPPORT.parents[1]
APS = ROOT / "Trio/Sources/APS"
HISTORY = "dea3a8246ae5f78926fe78a2057f59b4f634cbac48f60c93e52c6a47961a3dbb"


def exactly(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Expected exactly one occurrence of {before!r}")
    return text.replace(before, after)


def member(text, start):
    """These three members end on a closing brace with exactly four leading spaces."""
    if text.count(start) != 1:
        raise ValueError(f"Recheck source boundaries for {start!r}")
    offset = text.index(start)
    end = "\n    }\n"
    return text[offset:text.index(end, offset) + len(end)]


def fixture():
    body = (SUPPORT / "SensorHarness/Intake.swift.in").read_text()
    history = (APS / "Storage/GlucoseStorage.swift").read_bytes()
    if sha256(history).hexdigest() != HISTORY:
        raise ValueError("Check BaseGlucoseStorage against the immutable v1.1.0 file")
    config = member(history.decode(), "    private enum Config {")
    spacing = member(history.decode(), "    func filterTooFrequentGlucose(_ glucose: [BloodGlucose], at date: Date)")
    intake = member((APS / "FetchGlucoseManager.swift").read_text(), "    private func glucoseStoreAndHeartDecision(")
    # The sole edit in the extracted method is the receiver of the call to sample().
    call = "TrioAdapt.BenchRuntime.shared.sample("
    intake = exactly(intake, call, "self.sample(")
    body = exactly(body, "// INSERT_STORAGE", config + "\n" + spacing)
    body = exactly(body, "// INSERT_FETCH", intake)
    if "BenchRuntime.shared" in body or "ensureCurrentPumpData" in body:
        raise ValueError("The fixture must not call a live runtime or driver")
    return body


def flags():
    if platform.system() == "Darwin":
        return ["-target", f"{platform.machine()}-apple-macosx14.0"], []
    if platform.system() != "Linux":
        raise RuntimeError("Run on Linux or macOS with Swift 6.2")
    fingerprint = sha256(subprocess.check_output(["swiftc", "--version"]))
    for path in sorted(SUPPORT.glob("*.swift")):
        fingerprint.update(path.read_bytes())
    folder = SUPPORT.parent / ".build" / ("linux-" + fingerprint.hexdigest())
    return ["-I", folder, "-Xfrontend", "-import-module", "-Xfrontend", "LinuxLocalization"], [
        folder / "libLinuxLocalization.a"
    ]


def run(configuration, render=fixture, additional=()):
    shared = ROOT / "AlgorithmPackage/.build" / configuration
    files = sorted((shared / "Trio.build").glob("*.swift.o"))
    imports, libraries = flags()
    if not files or any(not item.is_file() for item in libraries):
        raise FileNotFoundError(f"First run Research/swift.sh test -c {configuration} --filter BenchReadingTests")
    for filename in ("BenchReading", "BenchLink", "BenchTiming", "BenchReadiness", *additional):
        source = APS / f"TrioAdapt/Bench/{filename}.swift"
        obj = shared / f"Trio.build/{filename}.swift.o"
        if obj not in files or obj.stat().st_mtime_ns < source.stat().st_mtime_ns:
            raise ValueError(f"Rebuild {configuration} after changing {source.name}")
    with tempfile.TemporaryDirectory(prefix="TrioAdapt-intake-") as folder:
        program = Path(folder) / "Intake.swift"
        binary = Path(folder) / "Intake"
        program.write_text(render())
        subprocess.run(["swiftc", "-parse-as-library", "-swift-version", "5", "-I", shared / "Modules",
                        *imports, program, *files, *libraries, "-o", binary], check=True)
        subprocess.run([binary], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-c", "--configuration", choices=["debug", "release"], default="debug")
    run(parser.parse_args().configuration)
