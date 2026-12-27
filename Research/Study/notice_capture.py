"""Create, verify and freeze the paired, synthetic 18-hour scheduling examples."""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import json
import os
from pathlib import Path
import shutil
import subprocess
from time import monotonic

from campaign import ROOT, PRODUCT, write_atomic
from fork_runner import publish
from notice import PILOTS, TRAIN, CALIBRATION, design, digest, encode, verify

HERE = Path(__file__).parent
SWIFT = ROOT / "Trio/Sources/APS/TrioAdapt"
OUT = ROOT / "Research/Results/TA09/Training"
TZ = "Europe/Berlin"


def identity(binary):
    bound = [HERE / name for name in ("NOTICE.md", "notice.py", "notice_capture.py")]
    bound.extend(SWIFT / "Generated" / name for name in ("MealTrees.swift", "MealSelection.swift", "ForecastSelection.swift"))
    return dict(binary_sha256=digest(binary.read_bytes()), inputs={f.name: digest(f.read_bytes()) for f in bound},
                tz=TZ, train=list(TRAIN), calibration=list(CALIBRATION), design_sha256=digest(encode(design())))


def prepare(work, source):
    binary, cache = work / "trio-study", work / "days"
    cache.mkdir(parents=True, exist_ok=True)
    if not binary.exists():
        shutil.copy2(source, binary)
    if source.read_bytes() != binary.read_bytes():
        raise ValueError("Unexpected binary")
    metadata = identity(binary)
    if not (work / "capture.json").exists() and any(cache.iterdir()):
        raise ValueError("Unidentified cache")
    publish(work, "capture.json", encode(metadata))
    return binary, cache, metadata


def capture(key, binary, cache, only):
    path = cache / ("-".join(map(str, key)) + ".json.gz")
    hit = path.exists()
    if hit:
        blob = gzip.decompress(path.read_bytes())
        raw = json.loads(blob)
        if encode(raw) != blob:
            raise ValueError("Noncanonical cache entry")
    elif not only:
        result = subprocess.run([binary, "notice-training", *map(str, key)], env={**os.environ, "TZ": TZ},
                                capture_output=True, timeout=300)
        if result.returncode or result.stderr:
            raise ValueError(f"{key}: study program failed or logged diagnostic messages {result.stderr[-500:]!r}")
        raw = json.loads(result.stdout)
        blob = encode(raw)
    else:
        raise FileNotFoundError(path)
    samples = verify(raw, key)
    if not hit:
        write_atomic(path, gzip.compress(blob, compresslevel=5, mtime=0))
    return samples, blob, hit


def totals(samples):
    return dict(days=len(samples), by_event=dict(Counter(x.event for x in samples)),
                locked=sum(x.locked for x in samples), insufficient=sum(x.insufficient for x in samples),
                eligible=sum(x.open for x in samples))


def check_counts(rows):
    if len(rows) != 25200 or sum(x.seed in TRAIN for x in rows) != 15120:
        raise ValueError("Expected 25,200 opportunities, including 15,120 before calibration")
    return {name: totals([x for x in rows if x.seed in seeds]) for name, seeds in (
        ("train_rows", TRAIN), ("calibration_rows", CALIBRATION))}


def load(folder=OUT):
    manifest = json.loads((folder / "capture.json").read_bytes())
    raw = gzip.decompress((folder / "daily.jsonl.gz").read_bytes())
    if (digest(raw) != manifest["uncompressed_sha256"] or manifest["train"] != list(TRAIN)
            or manifest["calibration"] != list(CALIBRATION)
            or manifest["design_sha256"] != digest(encode(design())) or manifest["tz"] != TZ):
        raise ValueError("Changed capture identity")
    rows = []
    for key, blob in zip(design(), raw.splitlines(), strict=True):
        record = json.loads(blob)
        if encode(record) != blob:
            raise ValueError("Changed serialization")
        rows.extend(verify(record, key))
    for label, count in check_counts(rows).items():
        if manifest[label] != count:
            raise ValueError(f"Inconsistent count {label}")
    return rows, manifest


def run(args):
    binary, cache, meta = prepare(args.cache, args.binary)
    planned = PILOTS if args.pilot else design()
    print(len(planned), "paired worlds", meta["binary_sha256"], flush=True)
    started, rows, payload, hits = monotonic(), [], bytearray(), 0
    for i, key in enumerate(planned, 1):
        examples, blob, hit = capture(key, binary, cache, args.cache_only)
        hits += int(hit)
        rows.extend(examples)
        payload.extend(blob + b"\n")
        if i == 1 or i % 100 == 0 or i == len(planned):
            print(f"{i}/{len(planned)} {monotonic()-started:.1f}s {len(rows)} opportunities {hits} cache entries", flush=True)
    if args.pilot:
        return
    if identity(binary) != meta:
        raise ValueError("Bound inputs changed during collection")
    counts = check_counts(rows)
    info = dict(**meta, **counts, uncompressed_sha256=digest(payload))
    args.output.mkdir(parents=True, exist_ok=True)
    publish(args.output, "daily.jsonl.gz", gzip.compress(payload, compresslevel=6, mtime=0))
    publish(args.output, "capture.json", (json.dumps(info, indent=2, sort_keys=True) + "\n").encode())
    if load(args.output) != (rows, info):
        raise ValueError("Changed training rows on archive round-trip")
    print("Verified", counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--cache-only", action="store_true")
    run(parser.parse_args())
