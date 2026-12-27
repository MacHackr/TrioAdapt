"""Generate and independently verify the complete TA-07 intervention matrix using a locked Swift executable."""
import argparse
import csv
from dataclasses import asdict
import gzip
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
from time import monotonic

from campaign import PRODUCT, ROOT, write_atomic
from meal_forks import FIELDS, HORIZON, audit, matrix
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
OUTPUT = ROOT / "Research/Results/TA07/Training"


def inputs(binary):
    files = (binary, HERE / "FORKS.md", HERE.parent / "Model/MEAL_MEMORY.md", HERE / "meal_forks.py",
             HERE / "meal_memory.py", HERE / "fork_runner.py", HERE / "sensor_runner.py", HERE / "metrics.py")
    return {p.name: sha256(p.read_bytes()).hexdigest() for p in files}


def prepare(folder, source, cases):
    folder.mkdir(parents=True, exist_ok=True)
    binary, cache = folder / "trio-study", folder / "forks"
    if not binary.exists():
        shutil.copy2(source, binary)
    if binary.read_bytes() != source.read_bytes():
        raise ValueError("Cache uses another binary")
    identity = inputs(binary)
    data = {"inputs": identity, "cases": [asdict(c) for c in cases], "tz": "Europe/Berlin"}
    manifest = json.dumps(data, sort_keys=True, indent=2).encode()
    file = folder / "fork-manifest.json"
    if not file.exists():
        if cache.exists() and any(cache.iterdir()):
            raise ValueError("No matching manifest for existing evidence")
        write_atomic(file, manifest)
    if file.read_bytes() != manifest:
        raise ValueError("Case matrix, study plan or implementation changed")
    cache.mkdir(exist_ok=True)
    return binary, cache, identity


def measure(binary, cache, case, cache_only=False):
    path = cache / (case.key + ".gz")
    if path.exists():
        return (*audit(case, *unpack(path.read_bytes())), True)
    if cache_only:
        raise FileNotFoundError(path)
    command = [binary, "forks", str(case.subject), str(case.seed), case.scenario]
    run = subprocess.run(command, env={**os.environ, "TZ": "Europe/Berlin"}, capture_output=True, timeout=300)
    if run.returncode:
        raise RuntimeError(run.stderr[-600:].decode(errors="replace"))
    metadata, rows = audit(case, run.stdout, run.stderr)
    write_atomic(path, pack(run.stdout, run.stderr))
    return metadata, rows, False


def table(rows, fields=None):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields or list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def publish(folder, name, data):
    path = folder / name
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f"{path} differs from the verified output")
    else:
        write_atomic(path, data)


def execute(args):
    planned = matrix()
    binary, cache, identity = prepare(args.cache, args.binary, planned)
    selected = planned
    if args.pilot:
        selected = [c for c in planned if (c.subject, c.seed, c.scenario) in (
            (1, 9031, "stable"), (2, 9032, "unannounced"), (901, 9033, "gap"), (904, 9034, "reverse")
        )]
    print(f"{len(selected)} cases, {identity['trio-study']}", flush=True)
    start, metadata, rows = monotonic(), [], []
    hits = 0
    for i, case in enumerate(selected, 1):
        try:
            item, decisions, cached = measure(binary, cache, case, args.cache_only)
        except Exception as error:
            raise RuntimeError(f"Failed at {case.key}") from error
        hits += int(cached)
        metadata.append(item)
        rows.extend(decisions)
        if i == 1 or i % 28 == 0 or i == len(selected):
            print(f"{i}/{len(selected)} {monotonic()-start:.1f}s {len(rows)} events {hits} cache entries", flush=True)
    if identity != prepare(args.cache, args.binary, planned)[2]:
        raise ValueError("Input changes during measurement")
    if args.pilot:
        print("Pilot audit only, no training set published")
        return
    if (len(set(x["source_sha256"] for x in metadata)) != len(planned)
            or len(set(x["evidence_sha256"] for x in metadata)) != len(planned)):
        raise ValueError("A source or evidence file is duplicated")
    raw = table(rows, FIELDS)
    labels = table(metadata)
    summary = {"inputs": identity, "sources": len(metadata), "decisions": len(rows),
               "excluded": sum(m["incomplete"] for m in metadata), "continuations": 4*len(rows),
               "followup_ticks": 4*HORIZON*len(rows), "sources_sha256": sha256(labels).hexdigest(),
               "uncompressed_sha256": sha256(raw).hexdigest(), "tz": "Europe/Berlin"}
    args.output.mkdir(parents=True, exist_ok=True)
    publish(args.output, "sources.csv", labels)
    publish(args.output, "decisions.csv.gz", gzip.compress(raw, compresslevel=6, mtime=0))
    publish(args.output, "manifest.json", (json.dumps(summary, indent=2, sort_keys=True) + "\n").encode())
    print(summary, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--pilot", action="store_true", help="Four technical checks without publishing any rows")
    execute(parser.parse_args())


if __name__ == "__main__":
    main()
