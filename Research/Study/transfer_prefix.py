"""TA-03 technical controls. No reference measurement is released by this program."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

from analyze import RESULTS, dataset
from campaign import BUILD, ROOT
from checkpoint import BINARIES
from fork_runner import publish
from metrics import LENGTH
from prefix import WIDTH, audit, execute, sha, split
from prefix_controls import collect, signature
from prefix_series import concordant, encode
from replay_audit import predictive_jobs, recompute
from transfer_direct import CONTROL, controls

HERE = Path(__file__).resolve().parent
REVISION = "8972ad3096917365c084a48184013cb9dd38374e"
PROGRAM = "251f6161831362591715d17f35293e90204503690ee7cba80990a6022826991a"
BASELINE = "3491b2b12894cabc5701f9b036be00e25c685485"
VERIFIER = ROOT / "Research/Support/verify_sources.py"
OUTPUT = RESULTS / "TA03"


def executable(folder):
    program = folder / "trio-study"
    if signature(program) != PROGRAM:
        raise ValueError("This audit is bound to the second TA-03 executable")
    return program


def check_sources():
    """Compare the effective source lists, resolving the symlinks in a fresh original archive."""
    with tempfile.TemporaryDirectory() as snapshot:
        archive = subprocess.check_output(["git", "archive", BASELINE, "AlgorithmPackage", "Trio/Sources",
                                           "TrioTests/OpenAPSSwiftTests", "GlucoseSmoothing"], cwd=ROOT)
        subprocess.run(["tar", "-xf", "-", "-C", snapshot], input=archive, check=True)
        subprocess.run([sys.executable, VERIFIER, Path(snapshot) / "AlgorithmPackage"], cwd=ROOT, check=True)


def foundation(folder, build=False):
    """Make the 320 replay checks cheap to revalidate before a series restart."""
    program = executable(folder)
    jobs = list(predictive_jobs(["transfer"]))
    if len(jobs) != 320:
        raise ValueError("The complete TA-03 pair of predictive series is required")
    files = ("TRANSFER_EXECUTION.md", "transfer_prefix.py", "transfer_direct.py", "replay_audit.py",
             "prefix.py", "prefix_controls.py", "prefix_series.py", "metrics.py")
    evidence = dict(revision=REVISION, binary_sha256=PROGRAM, upstream=BASELINE, original_sources=73,
                    verifier_sha256=signature(VERIFIER), replays=len(jobs),
                    replay_sha256=sha(encode({case.key: expected for case, expected in jobs})),
                    inputs={name: signature(HERE / name) for name in files})
    if build:
        check_sources()
        for i, (case, expected) in enumerate(jobs, 1):
            recompute(program, case, expected)
            if i % 80 == 0:
                print(f"{i}/{len(jobs)} predictive trajectories verified", flush=True)
        executable(folder)
        publish(folder, "foundation.json", encode(evidence))
    if (folder / "foundation.json").read_bytes() != encode(evidence):
        raise ValueError("Unverified transfer executable, protocol or predictive results")
    return evidence


def combined_controls(root, build=False):
    folder = root / "transfer-prefix"
    report = foundation(folder)
    receipts = collect(root, folder, build)
    direct = controls(root)
    cases = list(CONTROL)
    base = folder / "probes/trio-101-8101"
    csv, meta = base.with_suffix(".csv"), base.with_suffix(".json")
    if build and not (csv.is_file() and meta.is_file()):
        raw, proof = execute(executable(folder), cases)
        audit(cases, raw, proof)
        publish(csv.parent, csv.name, b"".join(raw))
        publish(meta.parent, meta.name, proof)
    traces, proof = split(csv.read_bytes()), meta.read_bytes()
    if traces != direct:
        raise ValueError("Historical 101/8101 controls differ from the transfer probes")
    rows, summary = audit(cases, traces, proof)
    concordant(rows, cases, dataset("transfer", "ablation"))
    summary.update(direct_binary=BINARIES["TA03"], bytes_compared=sum(map(len, direct)))
    receipts["controls"].append(summary)
    receipts["calls"] += summary["calls"]
    receipts["saved"] += summary["saved"]
    receipts["foundation"] = report
    if (len(receipts["controls"]) != 4 or any(len(c["traces"]) != WIDTH for c in receipts["controls"])
            or receipts["calls"] + receipts["saved"] != 4 * WIDTH * LENGTH):
        raise ValueError("Incomplete 40-case audit")
    executable(folder)
    return receipts


def approved(root, output=OUTPUT, build=False, write=False):
    result = combined_controls(root, build)
    path = output / "prefix-controls.json"
    if write:
        publish(output, path.name, encode(result))
    if path.read_bytes() != encode(result):
        raise ValueError("Unverified transfer controls")
    print("40/40 complete histories identical.", result["calls"], "calls and", result["saved"],
          "duplicate calls avoided.", flush=True)
    return PROGRAM, signature(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--foundation", action="store_true", help="Repeat source validation and all predictive cases only")
    parser.add_argument("--build", action="store_true", help="Generate any missing batches of ten controls")
    parser.add_argument("--write", action="store_true", help="Record a successful 40-case comparison")
    opts = parser.parse_args()
    if opts.foundation:
        if opts.build or opts.write:
            parser.error("The foundation check is a separate prerequisite")
        foundation(opts.root / "transfer-prefix", True)
    else:
        approved(opts.root, build=opts.build, write=opts.write)
