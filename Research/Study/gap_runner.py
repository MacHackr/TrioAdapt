"""TA-08 grouped acquisition. The 52 simulations of one source must all pass their checks together."""
from __future__ import annotations

import argparse
import csv
from dataclasses import asdict
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
from time import monotonic

from analyze import RESULTS, dataset
from campaign import BUILD, PRODUCT, write_atomic
from fork_runner import publish, table
from gaps import CELLS, PLANS, audit, digest, sources
from metrics import Case
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
OUTPUT = RESULTS / "TA08"


def previous(plan):
    source = RESULTS/"TA06"/f"sensor-{plan}.csv"
    index = {}
    with source.open(newline="") as stream:
        for record in csv.DictReader(stream):
            if (record["arm"], record["fault"], record["route"]) != ("combined", "gap15", "11"):
                continue
            c = Case("combined", int(record["subject"]), int(record["seed"]), record["scenario"], "fixed")
            if c in index:
                raise ValueError(f"{c.key}: duplicated TA-06b record")
            index[c] = (record["source_sha256"], record["diagnostic_sha256"])
    if set(index) != {case for case in sources(plan) if case.policy == "fixed"}:
        raise ValueError("Incomplete TA-06b archive")
    return index


def earlier(root, plan, index, case):
    if case.policy != "fixed":
        return None
    original, raw = unpack((root/plan/(case.key+".gz")).read_bytes())
    if (digest(original), digest(raw)) != index[case]:
        raise ValueError("Raw files disagree with archived TA-06b evidence")
    record, = (r for r in json.loads(raw)["traces"] if r["fault"] == "gap15" and r["route"] == "11")
    return record


def inputs(plan, binary_hash):
    files = [HERE/name for name in ("GAPS.md", "gap_runner.py", "gaps.py", "meal_forks.py",
                                     "metrics.py", "sensor.py", "sensor_runner.py", "prefix.py")]
    files += [RESULTS/"TA06"/f"sensor-{plan}.csv", RESULTS/"TA04"/f"{plan}-reversible-calibrated-combined.csv"]
    return {**{p.name: digest(p.read_bytes()) for p in files}, "trio-study": binary_hash}


def manifest(plan, binary_hash):
    return {"inputs": inputs(plan, binary_hash), "plan": plan, "tz": "Europe/Berlin",
            "cases": [asdict(c) for c in sources(plan)], "cells": list(CELLS)}


def encode(record):
    return (json.dumps(record, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def prepare(work, source, plan):
    cache = work/plan
    cache.mkdir(parents=True, exist_ok=True)
    binary = work/"trio-study"
    if not binary.exists():
        shutil.copy2(source, binary)
    if source.read_bytes() != binary.read_bytes():
        raise ValueError("Wrong executable for the cache")
    contents = manifest(plan, digest(binary.read_bytes()))
    path = work/(plan+".json")
    if not path.exists() and not any(cache.iterdir()):
        write_atomic(path, encode(contents))
    if not path.exists() or path.read_bytes() != encode(contents):
        raise ValueError("Use the original cache inputs or a new working directory")
    return binary, cache, contents


def measure(binary, cache, case, ref, control, cached_only):
    path = cache / f"{case.key}.gz"
    hit = path.exists()
    if not hit:
        if cached_only:
            raise FileNotFoundError(path)
        result = subprocess.run([binary, "gaps", str(case.subject), str(case.seed), case.scenario, case.policy],
                                env={**os.environ, "TZ": "Europe/Berlin"}, capture_output=True, timeout=600)
        if result.returncode:
            raise RuntimeError(f"{case.key}: {result.stderr[-500:]!r}")
        raw, evidence = result.stdout, result.stderr
    else:
        raw, evidence = unpack(path.read_bytes())
    rows = audit(case, raw, evidence, ref, control)
    if not hit:
        write_atomic(path, pack(raw, evidence))
    return rows, hit


def execute(args, plan):
    binary, cache, contents = prepare(args.cache, args.binary, plan)
    planned, old, baseline = sources(plan), previous(plan), dataset(plan, "combined")
    if args.pilot:
        planned = [c for c in planned if (c.subject, c.seed, c.scenario, c.policy) in (
            (3, 4101, "up", "fixed"), (107, 8101, "down", "fixed"),
            (204, 9101, "pulseDown", "standard"), (208, 9101, "stable", "fixed")
        )]
    print(plan, len(planned), "x", len(CELLS), contents["inputs"]["trio-study"], flush=True)
    start, rows, hits = monotonic(), [], 0
    for i, case in enumerate(planned, 1):
        try:
            controls = earlier(args.previous, plan, old, case)
            group, hit = measure(binary, cache, case, baseline[case], controls, args.cache_only)
        except Exception as error:
            raise RuntimeError(f"{case.key}: analysis failed") from error
        rows.extend(group)
        hits += int(hit)
        if i == 1 or i % 5 == 0 or i == len(planned):
            print(plan, f"{i}/{len(planned)} {monotonic()-start:.1f}s {len(rows)} trials {hits} cache entries", flush=True)
    if contents != prepare(args.cache, args.binary, plan)[2]:
        raise ValueError("Inputs changed during study")
    if args.pilot:
        return
    full = table(rows)
    summary = dict(inputs=contents["inputs"], plan=plan, sources=len(planned), trials=len(rows),
                   uncompressed_sha256=digest(full), design_sha256=digest(encode(contents)), tz=contents["tz"])
    args.output.mkdir(parents=True, exist_ok=True)
    publish(args.output, f"{plan}-observations.csv.gz", gzip.compress(full, compresslevel=6, mtime=0))
    publish(args.output, f"{plan}-manifest.json", encode(summary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--previous", type=Path, default=BUILD/"sensor")
    parser.add_argument("--plans", nargs="+", choices=PLANS, default=PLANS)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        execute(args, plan)


if __name__ == "__main__":
    main()
