"""Resumable process-isolated Swift trials. Synthetic input only. See Research/PROTOCOL.md."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
from dataclasses import asdict
import gzip
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from metrics import Case, SCENARIOS, score

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "Research/.build"
PRODUCT = ROOT / "AlgorithmPackage/.build/release/trio-study"
CHALLENGES = ("rampUp", "rampDown", "briefUp", "briefDown", "reverse", "gap", "bias", "compression",
              "peripheral", "hepatic", "slowAbsorption", "unannounced", "mildUp", "mildDown", "strongUp", "strongDown")
CADENCE = {"cadence": "validation", "cadence-primary": "primary", "cadence-transfer": "transfer"}
# TA-11 labels are controlled initial conditions of four profiles, never independent seeds.
# Run only through the dedicated paired harness, not the general single-case CLI.
OFFSETS = {"offset": (9301, 9302), "offset-low": (9301,), "offset-high": (9302,), "offset-neutral": (9300,)}
PLANS = ("pilot", "primary", "stress", "settings", "model", "transfer", "validation", "development",
         "coordination", *CADENCE)


def design(name):
    if name in OFFSETS:
        return range(401, 405), OFFSETS[name], SCENARIOS, ("fixed", "standard"), ("nominal",)
    if name in CADENCE:
        profiles, seeds, scenarios, _, options = design(CADENCE[name])
        return profiles, seeds, scenarios, ("spaced",), options
    if name == "validation":
        return range(201, 209), (9101,), SCENARIOS, ("fixed", "standard"), ("nominal",)
    if name == "coordination":
        return range(301, 309), (9201,), SCENARIOS, ("fixed", "standard"), ("nominal",)
    if name == "pilot":
        return range(1, 3), (101, 102), SCENARIOS, ("fixed", "standard"), ("nominal",)
    if name == "primary":
        return range(3, 11), range(4101, 4105), SCENARIOS, ("fixed", "standard"), ("nominal",)
    if name == "development":
        scenarios = SCENARIOS + ("briefUp", "briefDown", "rampUp", "rampDown", "reverse",
                                 "compression", "gap", "bias", "unannounced")
        return (1, 2, 901, 902, 903, 904), (9001, 9002), scenarios, ("fixed", "standard"), ("development",)
    if name == "transfer":
        return range(101, 109), (8101, 8102), SCENARIOS, ("fixed", "standard"), ("nominal",)
    if name == "stress":
        return range(3, 11), (5101, 5102), CHALLENGES, ("fixed",), ("nominal",)
    if name == "settings":
        return range(3, 11), (6101, 6102), ("up", "down"), ("strict", "lenient"), ("nominal",)
    if name == "model":
        return range(3, 11), (7101, 7102), ("up", "down", "stable"), ("fixed",), ("quest", "noRescue")
    raise ValueError(f"Unknown design {name}")


def cases(name, arms):
    return [Case(*params) for params in product(arms, *design(name))]


def write_atomic(path, data):
    pending = path.with_suffix(path.suffix + f".{os.getpid()}.part")
    pending.write_bytes(data)
    pending.replace(path)


def run_one(binary, cache, case):
    path = cache / (case.key + ".csv.gz")
    if path.exists():
        data = gzip.decompress(path.read_bytes())
        return score(case, data), True
    result = subprocess.run([binary, *case.arguments], env={**os.environ, "TZ": "Europe/Berlin"},
                            capture_output=True, timeout=1200)
    if result.returncode:
        raise RuntimeError(f"{case.key}: status {result.returncode} {result.stderr.decode(errors='replace')[-1000:]}")
    metrics = score(case, result.stdout)
    write_atomic(path, gzip.compress(result.stdout, compresslevel=5, mtime=0))
    return metrics, False


def write_summary(path, rows):
    pending = path.with_suffix(".csv.part")
    with pending.open("w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    pending.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=PLANS)
    parser.add_argument("--arms", nargs="+", required=True, help="Arm names supported by this binary")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--output", type=Path, required=True, help="Dedicated experiment directory with raw cache")
    parser.add_argument("--scenarios", nargs="+", help="Restrict a pilot or split a campaign")
    parser.add_argument("--policies", nargs="+")
    parser.add_argument("--subjects", nargs="+", type=int)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be positive")
    jobs = cases(args.plan, args.arms)
    for selected, field in [(args.scenarios, "scenario"), (args.policies, "policy"), (args.subjects, "subject")]:
        if selected:
            if set(selected) - {getattr(job, field) for job in jobs}:
                parser.error(f"Invalid {field} for this plan")
            jobs = [job for job in jobs if getattr(job, field) in selected]
    if not jobs or len(set(jobs)) != len(jobs):
        parser.error("Expected unique cases")
    work = args.output.resolve()
    folder = work / "traces"
    folder.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(args.binary.read_bytes()).hexdigest()
    binary = work / "trio-study"
    if binary.exists():
        if hashlib.sha256(binary.read_bytes()).hexdigest() != digest:
            parser.error("Binary differs from cache. Choose a new output directory or pass its stored binary explicitly.")
    else:
        shutil.copy2(args.binary, binary)
    key = "-".join([args.plan, *args.arms])
    provenance = {
        "commit_at_invocation": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "binary_sha256": digest, "tz": "Europe/Berlin", "plan": args.plan, "cases": [asdict(c) for c in jobs]
    }
    write_atomic(work / (key + ".json"), json.dumps(provenance, indent=2).encode())
    results, errors = {}, []
    started = time.monotonic()
    print(f"{key} | {len(jobs)} cases | {args.jobs} workers | binary {digest}", flush=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        futures = {pool.submit(run_one, binary, folder, case): case for case in jobs}
        for done, future in enumerate(as_completed(futures), start=1):
            case = futures[future]
            try:
                results[case], cached = future.result()
                status = "cached" if cached else "computed"
            except Exception as error:
                status = str(error)
                errors.append({"case": case.key, "error": status})
            print(f"{done}/{len(jobs)} {time.monotonic()-started:.1f}s {case.key} {status}", flush=True)
    write_atomic(work / (key + "-failures.json"), json.dumps(errors, indent=2).encode())
    if errors:
        sys.exit(f"{len(errors)} failures. No complete summary produced. Inspect the failure manifest.")
    write_summary(work / (key + ".csv"), [results[job] for job in jobs])


if __name__ == "__main__":
    main()
