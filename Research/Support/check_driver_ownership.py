"""Replay old driver lifecycle callbacks against a new in-memory subscription. No radio or persistent store."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from check_sensor_pipeline import member, APS, SUPPORT, exactly


def fixture():
    src = (APS/"CGM/PluginSource.swift").read_text()
    dev = (APS/"DeviceDataManager.swift").read_text()
    fetch = (APS/"FetchGlucoseManager.swift").read_text()
    if fetch.count("@MainActor func deleteGlucoseSource()") != 2 or "func deleteGlucoseSource() async" in fetch:
        raise ValueError("Check sender identity and deletion at the same main actor turn")
    if src.count("guard let self, self.activeOwner(of: manager) != nil else { return }") != 3:
        raise ValueError("Check the source again on each queue hop")
    status = member(dev, "    func pumpManager(_ pumpManager: PumpManager, didUpdate status:")
    if "dispatchPrecondition(condition: .onQueue(processQueue))\n        guard self.pumpManager === pumpManager" not in status:
        raise ValueError("Check current pump before accepting a status")
    if "guard self.pumpManager === pumpManager else { return }\n                    self.rawPumpManager" not in dev:
        raise ValueError("Recheck queued persistence before storing the pump")
    sensors = [member(src, x) for x in (
        "    private func activeOwner(of manager:",
        "    func cgmManagerWantsDeletion(",
        "    func cgmManagerDidUpdateState(",
        "    func cgmManager(_ manager: CGMManager, didUpdate status:"
    )]
    pumps = [member(dev, x) for x in (
        "    func pumpManagerDidUpdateState(",
        "    func pumpManagerWantsDeletion(",
        "    func pumpManagerPumpWasReplaced(",
        "    func pumpManager(_ manager: PumpManager, didAdjustPumpClockBy",
        "    func pumpManager(_ manager: PumpManager, didError"
    )]
    code = (SUPPORT/"SensorHarness/Owners.swift.in").read_text()
    code = exactly(code, "    // SENSOR_MEMBERS", "\n".join(sensors))
    return exactly(code, "    // PUMP_MEMBERS", "\n".join(pumps))


if __name__ == "__main__":
    with TemporaryDirectory(prefix="TrioAdapt-owners-") as directory:
        source = Path(directory)/"Owners.swift"
        source.write_text(fixture())
        target = source.with_suffix("")
        subprocess.run(["swiftc", "-parse-as-library", "-swift-version", "5", source, "-o", target], check=True)
        subprocess.run([target], check=True, timeout=60)
