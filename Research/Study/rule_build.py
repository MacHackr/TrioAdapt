"""TA-25c. Build the original TA-01 study in a new Git archive with a synthetic daily count rule."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess as sp
import sys

ROOT = Path(__file__).resolve().parents[2]
REVISION = "40664087d1d816cb9a429cbafd20d9551df3af57"
BASELINE = "3491b2b12894cabc5701f9b036be00e25c685485"
FILE = Path("Trio/Sources/APS/TrioAdapt/Scenario.swift")
DIGEST = "3b2744237f889532c8a538507551508a80dfb8ec63c84ec6ea1fcdd23cba73ab"
DEFAULT = ROOT / "Research/.build/rule-completion"
SOURCES = ("AlgorithmPackage", "Trio/Sources", "TrioTests", "GlucoseSmoothing")
BEFORE = """            let n = readings.count
            let lowLimit = policy == .strict ? 2 : policy == .lenient ? 6 : 4
            let highLimit = policy == .strict ? 20 : policy == .lenient ? 30 : 25
            let direction: Int
            if low > lowLimit * n || veryLow > n {
                direction = -1
            } else if high > highLimit * n, low < n {
                direction = 1"""
AFTER = """            precondition(policy == .standard && readings.count == day)
            let rule = ProcessInfo.processInfo.environment["TA25C_RULE"]!.split(separator: "_").map { Int($0)! }
            precondition(rule.count == 4 && (11 ... 13).contains(rule[0]) && (2 ... 4).contains(rule[1]))
            precondition((72 ... 74).contains(rule[2]) && (1 ... 3).contains(rule[3]))
            let direction: Int
            if low >= rule[0] * 100 || veryLow >= rule[1] * 100 {
                direction = -1
            } else if high >= rule[2] * 100, low <= rule[3] * 100 {
                direction = 1"""


def digest(data):
    return sha256(data).hexdigest()


def patched(data):
    if digest(data) != DIGEST or data.count(BEFORE.encode()) != 1:
        raise ValueError("Unexpected observer source")
    return data.replace(BEFORE.encode(), AFTER.encode())


def git_data():
    return sp.check_output(["git", "show", f"{REVISION}:{FILE}"], cwd=ROOT)


def extract(ref, path):
    path.mkdir()
    with sp.Popen(["git", "archive", ref, *SOURCES], cwd=ROOT, stdout=sp.PIPE) as archive:
        sp.run(["tar", "-xf", "-", "-C", path], stdin=archive.stdout, check=True)
        if archive.wait() != 0:
            raise RuntimeError("Archive creation failed")


def build(folder):
    folder.mkdir(exist_ok=False, parents=True)
    work, baseline = folder/"study", folder/"baseline"
    extract(REVISION, work)
    extract(BASELINE, baseline)
    source = work / FILE
    if source.is_symlink() or source.read_bytes() != git_data():
        raise ValueError("Expected the unmodified study archive")
    source.write_bytes(patched(source.read_bytes()))
    package = work/"AlgorithmPackage"
    verify = ("import sys;from pathlib import Path;"
              "from verify_sources import verify;verify(Path(sys.argv[1]), Path(sys.argv[2]))")
    sp.run([sys.executable, "-B", "-c", verify, baseline/"AlgorithmPackage", package],
           cwd=ROOT/"Research/Support", check=True)
    sp.run([ROOT/"Research/swift.sh", "build", "-c", "release", "--product", "trio-study"],
           cwd=ROOT, check=True, env=dict(os.environ, TRIO_PACKAGE=str(package)))
    target = package/".build/release/trio-study"
    facts = dict(study=REVISION, reference=BASELINE, source=str(FILE), before=DIGEST,
                 after=digest(source.read_bytes()), binary=digest(target.read_bytes()), original_sources=73,
                 compiler=sp.check_output(["swiftc", "--version"], text=True).strip().splitlines())
    (folder/"build.json").write_text(json.dumps(facts, indent=2, sort_keys=True)+"\n")
    print(facts, flush=True)
    return target


def verified(folder):
    target = folder/"study/AlgorithmPackage/.build/release/trio-study"
    facts = json.loads((folder/"build.json").read_text())
    source = folder/"study"/FILE
    if facts != dict(study=REVISION, reference=BASELINE, source=str(FILE), before=DIGEST,
                     after=digest(patched(git_data())), original_sources=73, binary=digest(target.read_bytes()),
                     compiler=facts["compiler"]) or digest(source.read_bytes()) != facts["after"]:
        raise ValueError("Changed rule build or source")
    return target, facts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=DEFAULT)
    args = parser.parse_args()
    build(args.folder.resolve())
    verified(args.folder.resolve())
