"""Run TA-07's 20 prespecified development variants. Separate fit, selection and evaluation."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
from time import monotonic

from campaign import ROOT, PRODUCT, write_atomic
from fork_runner import publish, table, OUTPUT as TRAINING
from meal_search import BASE, CANDIDATES, COLUMNS, MATRIX, flatten, rank_all, verify

HERE = Path(__file__).parent
OUTPUT = TRAINING.parent / "Selection"
GENERATED = ROOT / "Trio/Sources/APS/TrioAdapt/Generated"
TZ = "Europe/Berlin"


def digest(data):
    return sha256(data).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def identity(binary_hash):
    files = [HERE / name for name in ("FORK_SELECTION.md", "FORKS.md", "meal_runner.py", "meal_search.py",
                                      "meal_forest.py", "meal_forks.py", "forecast_search.py", "metrics.py")]
    files += [TRAINING/"manifest.json", TRAINING/"forest-audit.json", GENERATED/"MealTrees.swift",
              GENERATED/"ForecastSelection.swift"]
    signatures = {p.name: digest(p.read_bytes()) for p in files}
    training = json.loads((TRAINING/"manifest.json").read_bytes())
    transfer = json.loads((TRAINING/"forest-audit.json").read_bytes())
    if (transfer["swift_sha256"] != signatures["MealTrees.swift"] or
            transfer["training"] != training["uncompressed_sha256"] or
            transfer["fit_source"] != signatures["meal_forest.py"] or
            transfer["selection_plan"] != signatures["FORK_SELECTION.md"]):
        raise ValueError("Inconsistent model export")
    return {**signatures, "trio-study": binary_hash}


def prepare(folder, source):
    folder.mkdir(parents=True, exist_ok=True)
    binary, cache = folder/"trio-study", folder/"candidates"
    cache.mkdir(exist_ok=True)
    if not binary.exists():
        shutil.copy2(source, binary)
    if binary.read_bytes() != source.read_bytes():
        raise ValueError("Existing cache uses different executable")
    hashes = identity(digest(binary.read_bytes()))
    data = encode(dict(inputs=hashes, tz=TZ, candidates=CANDIDATES, matrix=MATRIX))
    manifest = folder/"selection.json"
    if not manifest.exists() and not any(cache.iterdir()):
        write_atomic(manifest, data)
    if not manifest.is_file() or manifest.read_bytes() != data:
        raise ValueError("Source, plan or executable changed. Use a separate directory")
    return binary, cache, hashes


def collect(binary, cache, candidate, base, cached_only=False):
    name, index = candidate
    path = cache / f"{name}-{index}.json"
    if not path.exists() and not cached_only:
        raw = subprocess.check_output([binary, "meal-search", name, str(index)],
                                      timeout=2400, env={**os.environ, "TZ": TZ})
        verify(json.loads(raw), candidate, base)
        write_atomic(path, raw)
    return verify(json.loads(path.read_bytes()), candidate, base)


def save(destination, measured, hashes):
    ranking, preferred = rank_all(measured)
    full = [row for c in CANDIDATES for row in flatten(c, measured[c])]
    counts, ranks = table(full, COLUMNS), table(ranking)
    summary = dict(inputs=hashes, tz=TZ, measurements=len(full), variants=len(measured),
                   cells_per_variant=len(MATRIX), uncompressed_sha256=digest(counts),
                   ranking_sha256=digest(ranks), selected=preferred["index"],
                   memory_zero_priority=sum(r["arm"] == "memory" and r["priority"] == "0" for r in ranking))
    destination.mkdir(parents=True, exist_ok=True)
    publish(destination, "measurements.csv.gz", gzip.compress(counts, compresslevel=6, mtime=0))
    publish(destination, "ranking.csv", ranks)
    publish(destination, "manifest.json", encode(summary))
    print("Selected", preferred["index"], "priority", preferred["priority"],
          "zero-priority memory candidates", summary["memory_zero_priority"], flush=True)


def execute(args):
    binary, cache, hashes = prepare(args.cache, args.binary)
    start = monotonic()
    print(f"{len(CANDIDATES)} variants x {len(MATRIX)} runs, {hashes['trio-study']}", flush=True)
    base = collect(binary, cache, BASE, None, args.cache_only)
    print(f"1/{len(CANDIDATES)} {monotonic()-start:.1f}s combined", flush=True)
    results = {BASE: base}
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        tasks = {pool.submit(collect, binary, cache, c, base, args.cache_only): c for c in CANDIDATES[1:]}
        for done in as_completed(tasks):
            c = tasks[done]
            results[c] = done.result()
            print(f"{len(results)}/{len(CANDIDATES)} {monotonic()-start:.1f}s {c[0]} {c[1]}", flush=True)
    if hashes != prepare(args.cache, args.binary)[2]:
        raise ValueError("Changed inputs during run")
    save(args.output, results, hashes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 5))
    execute(parser.parse_args())


if __name__ == "__main__":
    main()
