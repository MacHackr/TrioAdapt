"""Reject any difference beyond the four byte-exact upstream Linux rate differences."""
from pathlib import Path
import platform
import sys


def check(snapshot):
    if platform.system() != "Linux":
        raise RuntimeError("Unexpected upstream failure outside Linux")
    rates = {
        "autosens-resistance": ("0.63", "0.625"),
        "dynamic-isf-sigmoid": ("0.03", "0.025"),
        "override-active": ("0.77", "0.75"),
        "post-meal-cob-active": ("0.33", "0.325"),
    }
    log = (snapshot / "oref.log").read_text()
    if "234 tests in 33 suites failed" not in log or "with 4 issues." not in log.splitlines()[-1]:
        raise RuntimeError("Unexpected upstream suite result. Inspect oref.log")
    root = snapshot / "TrioTests/OpenAPSSwiftTests/Parity/goldens"
    if set(root.rglob("actual-*.json")) != {root / key / "actual-determination.json" for key in rates}:
        raise RuntimeError("Unexpected set of upstream differences")
    for name, (gold, actual) in rates.items():
        folder = root / name
        expected = (folder / "determination.json").read_bytes()
        for fragment in ('"rate" : {},', "low temp of {}U/h."):
            original = fragment.format(gold).encode()
            if expected.count(original) != 1:
                raise RuntimeError(f"Unknown upstream fixture in {name}")
            expected = expected.replace(original, fragment.format(actual).encode())
        if expected != (folder / "actual-determination.json").read_bytes():
            raise RuntimeError(f"Additional mismatch in {name}")
        print(f"Known upstream mismatch {name}: golden {gold}, observed {actual} (rate + reason)")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
