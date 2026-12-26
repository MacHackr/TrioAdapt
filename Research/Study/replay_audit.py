"""Recompute locked synthetic trials and verify full trace digests, independently of existing caches."""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import subprocess
from time import monotonic

from analyze import RESULTS, dataset
from campaign import PRODUCT, cases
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--plans", nargs="+", choices=(*PLANS, "transfer", "validation"), default=PLANS)
    parser.add_argument("--sample-trio", action="store_true", help="Include the first complete, saved primary reference case")
    parser.add_argument("--only-sample", action="store_true", help="First case per predictive arm and plan")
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
    for plan in args.plans:
        records = dataset(plan, "ablation")
        for arm in ("adapt", "ablation"):
            selected = cases(plan, [arm])
            for case in (selected[:1] if args.only_sample else selected):
                jobs.append((case, records[case]["sha256"]))
    start = monotonic()
    for i, (case, expected) in enumerate(jobs, 1):
        recompute(args.binary, case, expected)
        if i == 1 or i == len(jobs) or i % 100 == 0:
            print(f"{i}/{len(jobs)} | {monotonic() - start:.1f}s | {case.key} verified", flush=True)
    if sha256(args.binary.read_bytes()).hexdigest() != digest:
        raise ValueError("Binary changed during the audit")


if __name__ == "__main__":
    main()
