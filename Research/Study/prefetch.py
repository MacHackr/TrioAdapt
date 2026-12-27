"""Assist an unchanged single-run campaign, without editing its manifest, summary or binary."""
from __future__ import annotations

import argparse
import fcntl
import gzip
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from time import monotonic

from campaign import run_one, write_atomic
from checkpoint import REFERENCE, verified
from metrics import score


def long_run(binary, cache, case):
    """Same invocation, scoring and serialization as run_one, but allow a busy host more wall time."""
    path = cache / (case.key + ".csv.gz")
    if path.exists():
        raise ValueError("A fresh private work directory is required")
    execution = subprocess.run([binary, *case.arguments], env={**os.environ, "TZ": "Europe/Berlin"},
                               capture_output=True, timeout=3600)
    if execution.returncode:
        raise RuntimeError(f"{case.key}: status {execution.returncode} "
                           f"{execution.stderr.decode(errors='replace')[-1000:]}")
    outcome = score(case, execution.stdout)
    write_atomic(path, gzip.compress(execution.stdout, compresslevel=5, mtime=0))
    return outcome, False


def pending(folder, planned, lead):
    """Leave a runway for the original forward-running workers, even through cache hits."""
    if lead < 4:
        raise ValueError("Keep at least four uncached cases for the existing workers")
    for case in planned:
        if not (folder / (case.key + ".csv.gz")).exists():
            if not lead:
                return case
            lead -= 1
    return None


def install(source, target):
    """Publish a complete file exclusively. Never replace pre-existing output."""
    try:
        os.link(source, target)
        return True
    except FileExistsError:
        if gzip.decompress(source.read_bytes()) != gzip.decompress(target.read_bytes()):
            raise ValueError(f"{target.name}: different histories for the same case")
        return False


def prepare(work, plan, arm):
    if arm == "trio" and plan in REFERENCE:
        study = REFERENCE[plan]
    elif arm == "logarithmic" and plan == "primary":
        study = "TA02"
    else:
        raise ValueError("Only originally serialized campaigns may be assisted")
    return verified(work, plan, arm, study)


def position(lead, slot):
    if slot not in (0, 1, 2) or lead < 4 or (slot and lead != 8):
        raise ValueError("Additional workers use fixed positions after 24 and 40 outstanding cases")
    return lead + slot*16, ("" if slot == 0 else f"-{slot}")


def retry(work, plan, arm, key):
    """Recompute a single already attempted case. Leave manifests and failure accounting to campaign.py."""
    planned = prepare(work, plan, arm)
    tasks = [c for c in planned if c.key == key]
    if len(tasks) != 1:
        raise ValueError("Supply the exact key of one planned case")
    candidate, = tasks
    traces = work / "traces"
    if not traces.is_dir():
        raise ValueError("Missing historical cache")
    filename = candidate.key + ".csv.gz"
    with (work / f".retry-{candidate.key}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (traces/filename).exists():
            return False
        with TemporaryDirectory(dir=work, prefix="retry-") as directory:
            temp = Path(directory)
            _, hit = long_run(work/"trio-study", temp, candidate)
            if hit or planned != prepare(work, plan, arm):
                raise ValueError("Changed case matrix or unexpected historical file")
            return install(temp/filename, traces/filename)


def assist(work, plan, arm, lead, limit, slot=0, *, extended=False):
    if limit is not None and limit <= 0:
        raise ValueError("Use a positive number of cases")
    lead, suffix = position(lead, slot)
    planned = prepare(work, plan, arm)
    traces = work / "traces"
    if not traces.is_dir():
        raise ValueError("Start the regular campaign first")
    with (work / f".assist-{plan}-{arm}{suffix}.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        start = monotonic()
        trials = 0
        while limit is None or trials < limit:
            candidate = pending(traces, planned, lead)
            if candidate is None:
                break
            name = candidate.key + ".csv.gz"
            with TemporaryDirectory(dir=work, prefix="ahead-") as directory:
                temp = Path(directory)
                runner = long_run if extended else run_one
                _, cached = runner(work / "trio-study", temp, candidate)
                if cached or prepare(work, plan, arm) != planned:
                    raise ValueError("Unexpected history or changed design")
                published = install(temp / name, traces / name)
            trials += 1
            print(f"{trials} {monotonic()-start:.1f}s {candidate.key} "
                  f"{'computed' if published else 'duplicate confirmed'}", flush=True)
        return trials


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=REFERENCE)
    parser.add_argument("arm", choices=("trio", "logarithmic"))
    parser.add_argument("work", type=Path)
    parser.add_argument("--lead", type=int, default=8, help="Leave at least this many outstanding cases in front")
    parser.add_argument("--slot", type=int, choices=(0, 1, 2), default=0,
                        help="Use 0 for normal assistance, 1 or 2 for additional workers with longer leads")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--extended", action="store_true", help="Allow 3600 instead of 1200 wall seconds per run")
    parser.add_argument("--retry", help="Only recompute this exact missing key with extended time")
    args = parser.parse_args()
    if args.retry is not None:
        if args.limit is not None or args.slot or args.lead != 8:
            parser.error("A single retry uses no parallel slot, lead or limit")
        installed = retry(args.work, args.plan, args.arm, args.retry)
        print(args.retry, "computed" if installed else "already present")
        print("Run the original campaign again after its first pass to verify the entire matrix.")
        raise SystemExit(0)
    count = assist(args.work, args.plan, args.arm, args.lead, args.limit, args.slot, extended=args.extended)
    print(f"{count} independent single histories. Finalize only with the original campaign and checkpoint.py.")
