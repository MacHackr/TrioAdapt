"""Compare the effective source lists, including symlinked SwiftPM sources."""
from pathlib import Path
import json
import subprocess
import sys


def sources(package):
    info = json.loads(subprocess.check_output(
        ["swift", "package", "--package-path", package, "describe", "--type", "json"]
    ))
    target = next(item for item in info["targets"] if item["name"] == "Trio")
    return {path: package / target["path"] / path for path in target["sources"]}


def verify(archive, checkout):
    before = sources(archive)
    after = sources(checkout)
    changed = [name for name, old in before.items()
               if name not in after or old.read_bytes() != after[name].read_bytes()]
    unexpected = [name for name in after if name not in before and not name.startswith("APS/TrioAdapt/")]
    if len(before) != 73 or changed or unexpected:
        raise RuntimeError(f"Original sources: {len(before)}, changed: {changed}, unexpected: {unexpected}")
    print(f"Identical algorithm package inputs: {len(before)}. Added TrioAdapt files: {len(after) - len(before)}.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]), Path("AlgorithmPackage"))
