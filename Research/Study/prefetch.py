"""Assist an unchanged single-run campaign, without editing its manifest, summary or binary."""
from __future__ import annotations

import argparse
import fcntl
import gzip
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from campaign import run_one
from checkpoint import REFERENCE, verified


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


def assist(work, plan, arm, lead, limit, slot=0):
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
                _, cached = run_one(work / "trio-study", temp, candidate)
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
    args = parser.parse_args()
    count = assist(args.work, args.plan, args.arm, args.lead, args.limit, args.slot)
    print(f"{count} independent single histories. Finalize only with the original campaign and checkpoint.py.")
