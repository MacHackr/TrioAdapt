"""Independent single-case replay of a complete seed across the four TA-07 predictive arms."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

from campaign import write_atomic
from forecast_audit import independent
from fork_runner import table, publish
from meal_decisions import choices
from meal_results import reproduce
from meal_runner import HERE, OUTPUT, TZ, digest, encode
from meal_search import BASE, CONSTANT, MATRIX, SEEDS
from metrics import Case
from sensor_runner import pack, unpack


def plan(selected):
    candidates = (BASE, CONSTANT, ("current", selected), ("memory", selected))
    return [(Case(name, *key, "development"), index) for name, index in candidates
            for key in MATRIX if key[1] == SEEDS[0]]


def review(case, index, raw, evidence, expected):
    counts, assessed = choices(case, index, raw, evidence)
    summary = independent(case, raw)
    actual = dict(counts=counts, assessed=assessed, summary=summary)
    if actual != expected:
        raise ValueError(f"{case.key}: single-case replay does not reproduce selection counts")
    return dict(**asdict(case), index=index, sha256=digest(raw), evidence=digest(evidence),
                announcements=sum(counts), assessed=sum(assessed))


def measure(binary, cache, case, index, expected, cached_only):
    path = cache / f"{index}-{case.key}.gz"
    hit = path.exists()
    if not hit:
        if cached_only:
            raise FileNotFoundError(path)
        result = subprocess.run([binary, "meal-audit", case.arm, str(index), str(case.subject), str(case.seed),
                                 case.scenario, case.policy],
                                env={**os.environ, "TZ": TZ}, capture_output=True, timeout=300)
        if result.returncode:
            raise RuntimeError(f"{case.key} failed: {result.stderr[-500:]!r}")
        raw, evidence = result.stdout, result.stderr
    else:
        raw, evidence = unpack(path.read_bytes())
    row = review(case, index, raw, evidence, expected)
    if not hit:
        write_atomic(path, pack(raw, evidence))
    return row, hit


def sources(binary_hash, folder):
    files = ("meal_audit.py", "meal_results.py", "meal_decisions.py", "meal_memory.py",
             "forecast_audit.py", "sensor_runner.py")
    return {"trio-study": binary_hash, "selection": digest((folder/"manifest.json").read_bytes()),
            **{name: digest((HERE/name).read_bytes()) for name in files}}


def execute(args):
    binary = args.cache/"trio-study"
    fingerprint = digest(binary.read_bytes())
    data, preferred = reproduce(fingerprint, args.output)
    planned = plan(preferred["index"])
    stamps = sources(fingerprint, args.output)
    cache = args.cache/"audit"
    cache.mkdir(parents=True, exist_ok=True)
    tag = args.cache/"audit.json"
    manifest = encode(dict(inputs=stamps, tz=TZ, cases=[(asdict(c), i) for c, i in planned]))
    if not tag.exists() and not any(cache.iterdir()):
        write_atomic(tag, manifest)
    if tag.read_bytes() != manifest:
        raise ValueError("Existing audit uses another measurement or audit revision")
    begin, rows, hits = monotonic(), [], 0
    for case, index in planned:
        expected = data[case.arm, index][case.subject, case.seed, case.scenario, case.policy]
        row, hit = measure(binary, cache, case, index, expected, args.cache_only)
        hits += int(hit)
        rows.append(row)
        if len(rows) == 1 or len(rows) % 28 == 0:
            print(f"{len(rows)}/{len(planned)} {monotonic()-begin:.1f}s {hits} cached", flush=True)
    if stamps != sources(digest(binary.read_bytes()), args.output):
        raise ValueError("Inputs changed during replay")
    content = table(rows)
    check = dict(inputs=stamps, tz=TZ, cases=len(rows), seed=SEEDS[0],
                 announcements=sum(r["announcements"] for r in rows),
                 assessed=sum(r["assessed"] for r in rows), sha256=digest(content))
    publish(args.output, "replay.csv", content)
    publish(args.output, "replay.json", encode(check))
    print("Verified", check["cases"], "single cases and", check["announcements"], "announcements.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    execute(parser.parse_args())


if __name__ == "__main__":
    main()
