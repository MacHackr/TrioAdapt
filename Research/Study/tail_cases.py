"""Spend otherwise idle workers on complete direct reference trials, starting at the end."""
from __future__ import annotations

import argparse
import fcntl
from pathlib import Path
from time import monotonic

from prefetch import prepare, retry

ARMS = {"primary": "logarithmic", "model": "trio", "cadence": "trio"}


def assist_tail(work, plan, reserve=4, limit=None):
    """Leave a leading runway for campaign.py. Never read an endpoint to choose the next trial."""
    if plan not in ARMS or reserve < 4 or (limit is not None and limit < 1):
        raise ValueError("Use a permitted single-history series and leave at least four outstanding")
    arm = ARMS[plan]
    planned = prepare(work, plan, arm)
    traces = work / "traces"
    if not traces.is_dir():
        raise ValueError("Start the master campaign first")
    begin = monotonic()
    count = 0
    while limit is None or count < limit:
        remaining = [c for c in planned if not (traces/(c.key+".csv.gz")).exists()]
        for case in reversed(remaining[reserve:]):
            # Independent file descriptions. A crash releases the claim, even with a stale lock file.
            with (work / f".tail-{case.key}.lock").open("a") as claim:
                try:
                    fcntl.flock(claim, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                if prepare(work, plan, arm) != planned:
                    raise ValueError("Changed case matrix")
                if retry(work, plan, arm, case.key):
                    count += 1
                    print(f"{count} {monotonic()-begin:.1f}s {case.key} computed", flush=True)
                break
        else:
            break
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=ARMS)
    parser.add_argument("work", type=Path)
    parser.add_argument("--reserve", type=int, default=4, help="Leave space for all active forward workers")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    total = assist_tail(args.work, args.plan, args.reserve, args.limit)
    print(total, "independent histories. Finalize only with the original campaign and checkpoint.py.")
