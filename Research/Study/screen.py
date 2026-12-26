"""Reproduce the two development-only stages fixed in SEARCH.md."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
from statistics import fmean
import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import time

from campaign import PRODUCT, write_atomic, write_summary
from metrics import DAY, SCENARIOS


def loss(row):
    weight = 100 / (6 * DAY)
    exposure = row["notInRange"] + 7 * row["low"] + 40 * row["veryLow"] + 10 * row["plasmaLow"]
    return weight * exposure + 1.5 * row["rescues"] + 10 * row["factorError"] + 2 * row["falseShift"]


def rank(result):
    stage = result["stage"]
    rows = result["rows"]
    seeds = [211, 212] if stage == 1 else range(301, 307)
    scenarios = SCENARIOS if stage == 1 else (*SCENARIOS, "reverse", "unannounced", "slowAbsorption")
    expected = set(product((1, 2), seeds, scenarios))
    keys = {(row["subject"], row["seed"], row["scenario"]) for row in rows}
    if keys != expected or len(keys) != len(rows):
        raise ValueError(f"Unexpected development inputs for stage {stage}")
    losses = sorted([loss(row) for row in rows], reverse=True)
    tail = fmean(losses[:math.ceil(len(losses)/5)])
    score = 0.6 * fmean(losses) + 0.4 * tail
    if not math.isfinite(score):
        raise ValueError("Invalid loss")
    return {"index": result["index"], "score": score, "mean": fmean(losses), "worst_fifth": tail,
            "n": len(rows), "low_ticks": sum(r["low"] for r in rows),
            "very_low_ticks": sum(r["veryLow"] for r in rows),
            "false_shifts": sum(r["falseShift"] for r in rows), **result["parameters"]}


def measure(binary, cache, index, stage):
    target = cache / f"s{stage}-{index:03d}.json"
    if not target.exists():
        output = subprocess.check_output([binary, "screen", str(index), str(stage)],
                                         env={**os.environ, "TZ": "Europe/Berlin"}, timeout=300)
        candidate = json.loads(output)
        if candidate["index"] != index or candidate["stage"] != stage:
            raise ValueError("Unexpected candidate")
        rank(candidate)
        write_atomic(target, output)
    return json.loads(target.read_bytes())


def screen(binary, work, jobs, stage, indices):
    started = time.monotonic()
    results = []
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        tasks = [pool.submit(measure, binary, work / "cache", i, stage) for i in indices]
        for j, task in enumerate(tasks, start=1):
            results.append(rank(task.result()))
            if j == len(indices) or j % 32 == 0:
                print(f"Stage {stage} | {j}/{len(indices)} | {time.monotonic() - started:.1f} s", flush=True)
    results.sort(key=lambda r: (r["score"], r["index"]))
    write_summary(work / f"stage{stage}.csv", results)
    print(f"Stage {stage} | first {results[0]}", flush=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    work = args.output.resolve()
    (work / "cache").mkdir(exist_ok=True, parents=True)
    binary = work / "trio-study"
    if not binary.exists():
        shutil.copy2(args.binary, binary)
    if args.binary.read_bytes() != binary.read_bytes():
        parser.error("Cached binary changed. Start another directory or pass its stored binary.")
    print("Binary SHA256", hashlib.sha256(binary.read_bytes()).hexdigest(), flush=True)
    rows = screen(binary, work, args.jobs, 1, range(513))
    shortlist = sorted({r["index"] for r in rows[:16]} | {0})
    ranking = screen(binary, work, args.jobs, 2, shortlist)
    winner = ranking[0]["index"]
    best = measure(binary, work / "cache", winner, 2)
    write_atomic(work / "selected.json", (json.dumps(best, sort_keys=True, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
