"""Trace four upstream golden differences on Linux using two immutable adjacent revisions."""
from __future__ import annotations

import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import tempfile

from verify_sources import sources

ROOT = Path(__file__).resolve().parents[2]
BASE = "3491b2b12894cabc5701f9b036be00e25c685485"
PREVIOUS = "8d04b334114488268293df3f6c3954d911da79ed"
CHANGE = "b1361cea712b15e53d643ac26d5ff6b1d43ec42f"
GOLD = "547abe44ba34b2b67ee0470ca6af5ef92d16804a"
ENGINE = "APS/OpenAPSSwift/DetermineBasal/DosingEngine.swift"
TESTS = Path("TrioTests/OpenAPSSwiftTests")
PARITY = TESTS/"Parity"
GOLDENS = PARITY/"goldens"
TABLE = TESTS/"PumpRateTables.swift"
CASES = {"autosens-resistance", "dynamic-isf-sigmoid", "override-active", "post-meal-cob-active"}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode().strip()


def tree(commit):
    lines = git("ls-tree", "-r", commit, "--", "AlgorithmPackage", "Trio/Sources", TESTS).splitlines()
    return {path: meta.split()[-1] for meta, path in (line.split("\t", 1) for line in lines)}


def verify_tree(directory, original, chosen):
    paths = sorted(chosen)
    require(all((directory/p).exists() for p in paths), "Missing archived inputs")
    values = subprocess.check_output(["git", "hash-object", "--no-filters", "--", *paths],
                                     cwd=directory).decode().splitlines()
    require(values == [original[name] for name in paths], "Modified archive sources or expectations")


def compare_sources(work):
    require(git("rev-parse", CHANGE+"^") == PREVIOUS, "Unexpected history")
    git("merge-base", "--is-ancestor", GOLD, PREVIOUS)
    git("merge-base", "--is-ancestor", CHANGE, BASE)
    before, after, baseline = (tree(ref) for ref in (PREVIOUS, CHANGE, BASE))
    changed = {p for p in before.keys() | after.keys() if before.get(p) != after.get(p)}
    require(changed == {"Trio/Sources/"+ENGINE, str(TESTS/"DetermineBasalAggressiveDosingTests.swift")},
            "Unexpected adjacent diff")
    one, two = (sources(work/ref/"AlgorithmPackage") for ref in (PREVIOUS, CHANGE))
    require(len(one) == 73 and one.keys() == two.keys(), "Different Swift source lists")
    algorithm = {"Trio/Sources/"+name for name in one}
    require({p for p in algorithm if before[p] != after[p]} == {"Trio/Sources/"+ENGINE},
            "Unexpected changed target source")
    fixtures = {p for p in baseline if p.startswith(str(PARITY)+"/")} | {str(TABLE)}
    require(len([p for p in fixtures if p.endswith("/determination.json")]) == 14, "Different parity set")
    require(len([p for p in fixtures if p.endswith(".json")]) == 70, "Different stage set")
    selected = fixtures | algorithm | {"AlgorithmPackage/Package.swift"}
    require(all(after.get(p) == baseline[p] for p in selected), "v1.1.0 uses different parity or calculation inputs")
    for p in fixtures:
        if p.endswith("/determination.json") and Path(p).parent.name in CASES:
            require(git("rev-parse", GOLD+":"+p) == baseline[p], "Golden changed after October")
    for ref, original in ((PREVIOUS, before), (CHANGE, after)):
        archive = work/ref
        verify_tree(archive, original, selected)
        text = (archive/TABLE).read_text()
        require("static let minimedGen23: [Decimal]" in text
                and "(0 ... 39).map { Decimal($0) / 40 }" in text, "Reassess the synthetic fixture table")
        require("PumpRateTables.minimedGen23" in (archive/PARITY/"ParityInputs.swift").read_text(),
                "Changed synthetic parity input")
    print("Both snapshots verified. 73 algorithm sources, one changed. 70 unchanged expected stage files.")


def exact_difference(expected, actual):
    """Check only the known test fixture row. Reject changes to any other field or byte."""
    value = json.loads(expected, parse_float=Decimal)["rate"]
    require(isinstance(value, Decimal) and 0 < value < 1, "Unexpected fixture value")
    supported = [Decimal(i)/40 for i in range(40)]
    rounded = max(x for x in supported if x <= value)
    require(rounded != value, "The synthetic fixture is already aligned")
    changed = expected
    for template in ('"rate" : {},', "low temp of {}U/h."):
        old = template.format(value).encode()
        require(expected.count(old) == 1, "Unexpected fixture structure")
        changed = changed.replace(old, template.format(rounded).encode())
    require(changed == actual, "Fixture has more than the two expected byte changes")


def verify_log(log, status, names, after):
    seen = re.findall(r'argument scenarioName → "([^"]+)" to "pipeline output matches golden" started\.', log)
    require(len(names) == len(seen) == 14 and set(seen) == names, "Missing, repeated or skipped case")
    result = "failed" if after else "passed"
    require(f'pipeline output matches golden" with 14 test cases {result} after' in log, "Wrong test result")
    require(f"Test run with 1 test in 1 suite {result} after" in log.splitlines()[-1], "Unexpected test run")
    require(status == int(after), "Unexpected upstream status")
    if after:
        require(log.splitlines()[-1].endswith("with 4 issues."), "Unexpected issue count")


def verify(work):
    compare_sources(work)
    outputs = {}
    for ref in (PREVIOUS, CHANGE):
        archive = work/ref
        root = archive/GOLDENS
        names = {path.parent.name for path in root.glob("*/determination.json")}
        verify_log((archive/"oref.log").read_text(), int((archive/"status").read_text()), names, ref == CHANGE)
        results = set(root.rglob("actual-*.json"))
        wanted = {root/c/"actual-determination.json" for c in CASES} if ref == CHANGE else set()
        require(results == wanted, "Unexpected parity differences")
        for actual in sorted(results):
            expected = actual.with_name("determination.json").read_bytes()
            exact_difference(expected, actual.read_bytes())
            outputs[actual.parent.name] = actual.read_bytes()
        print(f"{ref[:9]} · {len(names)} scenarios · {len(results)} differing files.")
    return outputs


def run():
    base = ROOT/"Research/.build"
    base.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="parity-history.", dir=base))
    print(work, flush=True)
    for ref in (PREVIOUS, CHANGE):
        archive = work/ref
        archive.mkdir()
        data = subprocess.check_output(["git", "archive", ref, "AlgorithmPackage", "Trio/Sources", TESTS], cwd=ROOT)
        subprocess.run(["tar", "-xf", "-", "-C", archive], input=data, check=True)
        env = dict(os.environ, TZ="Europe/Berlin", TRIO_PACKAGE=str(archive/"AlgorithmPackage"))
        with (archive/"oref.log").open("xb") as stream:
            job = subprocess.run([ROOT/"Research/swift.sh", "test", "--filter", "ParityGoldenTests"],
                                 cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT, check=False)
        (archive/"status").write_text(f"{job.returncode}\n")
    return work


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path, help="Reuse two complete local history archives")
    parser.add_argument("--baseline", type=Path, help="Also compare to an archive from Research/reference.sh")
    args = parser.parse_args()
    require(platform.system() == "Linux", "Check the Apple build independently")
    outputs = verify(args.check.resolve() if args.check else run())
    if args.baseline:
        from check_parity import check
        check(args.baseline)
        for name, result in outputs.items():
            require(result == (args.baseline/GOLDENS/name/"actual-determination.json").read_bytes(),
                    "Different v1.1.0 diagnostic bytes")
        print("All four diagnostics match the original baseline run byte for byte.")
