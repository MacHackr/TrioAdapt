"""Recompute locked synthetic trials and verify full trace digests, independently of existing caches."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from time import monotonic

from analyze import FORECAST_ARMS, RESULTS, dataset
from campaign import CADENCE, PRODUCT, cases
from inference import load

PLANS = ("primary", "stress", "settings", "model")


def recompute(binary: Path, case, expected: str):
    result = subprocess.run([binary, *case.arguments], env={**os.environ, "TZ": "Europe/Berlin"},
                            capture_output=True, timeout=1200)
    if result.returncode:
        raise RuntimeError(f"{case.key}: status {result.returncode} {result.stderr.decode(errors='replace')[-1000:]}")
    actual = sha256(result.stdout).hexdigest()
    if actual != expected:
        raise ValueError(f"{case.key}: {actual} differs from stored {expected}")


def predictive_jobs(plans, extended=False, sample=False):
    seen = set()
    for plan in plans:
        group = [plan] + ([key for key, base in CADENCE.items() if base == plan] if extended else [])
        for name in group:
            records = dataset(name, "combined" if extended else "ablation")
            arms = ["adapt", "ablation"]
            if extended:
                arms.extend(("combined",) if name in CADENCE else FORECAST_ARMS)
            for arm in arms:
                selected = cases(name, [arm])
                for case in (selected[:1] if sample else selected):
                    if case in seen:
                        raise ValueError(f"{case.key} encountered twice")
                    seen.add(case)
                    yield case, records[case]["sha256"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--plans", nargs="+", choices=(*PLANS, "transfer", "validation"), default=PLANS)
    parser.add_argument("--sample-trio", action="store_true", help="Include the first complete, saved primary reference case")
    parser.add_argument("--only-sample", action="store_true", help="First case per predictive arm and plan")
    parser.add_argument("--forecasts", action="store_true", help="Include TA-04 methods and matching TA-05 schedules")
    args = parser.parse_args()
    digest = sha256(args.binary.read_bytes()).hexdigest()
    print("Release under test", digest, flush=True)
    jobs = []
    if args.sample_trio:
        plan = cases("primary", ["trio"])
        table = RESULTS / "TA01/primary-trio.csv"
        if not table.is_file():
            table = table.with_suffix(".partial.csv")
            plan = plan[:len(table.read_text().splitlines()) - 1]
        ref = load(table, plan)
        jobs.append((plan[0], ref[plan[0]]["sha256"]))
    jobs.extend(predictive_jobs(args.plans, args.forecasts, args.only_sample))
    start = monotonic()
    for i, (case, expected) in enumerate(jobs, 1):
        recompute(args.binary, case, expected)
        if i == 1 or i == len(jobs) or i % 100 == 0:
            print(f"{i}/{len(jobs)} | {monotonic() - start:.1f}s | {case.key} verified", flush=True)
    if sha256(args.binary.read_bytes()).hexdigest() != digest:
        raise ValueError("Binary changed during the audit")


if __name__ == "__main__":
    main()
