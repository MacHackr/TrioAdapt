"""Generate TA-10 passive histories with a fixed study build, checking every interval independently."""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

from campaign import BUILD, ROOT, write_atomic
from fork_runner import publish, table
from prefix import sha, TZ
from prefix_series import encode
from regime_audit import SUBJECTS, FIELDS, QUANTA, STEPS, audit, design
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
TARGET = ROOT / "Research/Results/TA10/Training"
EXECUTABLE = BUILD / "regime-data/trio-study"
GROUPS = {"pilot": (9992, 10000), "fit": (10000, 10384), "stopping": (10384, 10448),
          "calibration": (10448, 10512), "test": (10512, 10576)}
COLUMNS = ("subject", "seed", "step", "count", "minimum", "target", "last_log", "previous_factor", *FIELDS)


def planned(group):
    start, stop = GROUPS[group]
    return [(s, seed) for seed in range(start, stop) for s in SUBJECTS]


def provenance(group, binary):
    names = ("regime_audit.py", "regime_runner.py", "metrics.py", "REGIMES.md", "sensor_runner.py")
    assignments = [design(*item) for item in planned(group)]
    return dict(group=group, subjects=list(SUBJECTS), seeds=list(GROUPS[group]),
                tz=TZ, binary_sha256=sha(binary.read_bytes()), histories=len(assignments),
                design_sha256=sha(encode(assignments)), feature_scale=QUANTA, log_scale=10**8,
                inputs={name: sha((HERE / name).read_bytes()) for name in names})


def prepare(group, binary, root):
    identity = provenance(group, binary)
    cache = root / group
    cache.mkdir(parents=True, exist_ok=True)
    if not (cache/"identity.json").is_file() and any(cache.iterdir()):
        raise ValueError(f"{group}: unverified existing cache")
    publish(cache, "identity.json", encode(identity))
    return cache, identity


def measure(binary, cache, subject, seed, cache_only=False):
    key = f"{subject}-{seed}"
    path = cache / f"{key}.gz"
    hit = path.exists()
    if hit:
        raw, proof = unpack(path.read_bytes())
    else:
        if cache_only:
            raise FileNotFoundError(path)
        result = subprocess.run([binary, "regime-training", str(subject), str(seed)], timeout=240, capture_output=True,
                                env={**os.environ, "TZ": TZ})
        if result.returncode:
            raise RuntimeError(f"{key} status {result.returncode} " + result.stderr[-700:].decode(errors="replace"))
        raw, proof = result.stdout, result.stderr
    doc = json.loads(proof)
    rows = audit(subject, seed, doc, raw)
    info = dict(**doc["design"], hourly=doc["hourly"], sensitivity=doc["sensitivity"],
                gramsPerUnit=doc["gramsPerUnit"], trace_sha256=sha(raw), proof_sha256=sha(proof),
                blocks=len(rows), eligible=sum(r["count"] >= 8 for r in rows))
    if not hit:
        write_atomic(path, pack(raw, proof))
    return rows, info, hit


def collect(group, binary, root, cache_only):
    cache, identity = prepare(group, binary, root)
    summaries, hits = [], 0
    start = monotonic()
    work = io.BytesIO()
    with gzip.GzipFile(fileobj=work, mode="wb", compresslevel=5, mtime=0) as zipped:
        with io.TextIOWrapper(zipped, encoding="utf-8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=COLUMNS, lineterminator="\n")
            writer.writeheader()
            for i, (subject, seed) in enumerate(planned(group), 1):
                try:
                    rows, details, hit = measure(binary, cache, subject, seed, cache_only)
                except Exception as error:
                    raise RuntimeError(f"{group} at {subject}/{seed}") from error
                hits += int(hit)
                summaries.append(details)
                writer.writerows(rows)
                if i == 1 or i % 48 == 0:
                    print(f"{group} {i}/{identity['histories']} {monotonic()-start:.1f}s {hits} cached", flush=True)
    if identity != provenance(group, binary):
        raise ValueError("Method changed during data collection")
    data = work.getvalue()
    sources = table(summaries)
    identity.update(sources_sha256=sha(sources), blocks_sha256=sha(gzip.decompress(data)),
                    blocks=sum(r["blocks"] for r in summaries), eligible=sum(r["eligible"] for r in summaries))
    if identity["blocks"] != len(STEPS) * len(planned(group)):
        raise ValueError("Incomplete number of landmarks")
    return identity, data, sources


def record(group, identity, data, sources, output, write):
    folder = output if group != "pilot" else output/"pilot"
    folder.mkdir(parents=True, exist_ok=True)
    manifest = f"{group}-manifest.json"
    documents = ((f"{group}-sources.csv", sources), (f"{group}-hours.csv.gz", data), (manifest, encode(identity)))
    for name, blob in documents:
        path = folder / name
        if write and not path.exists():
            publish(folder, name, blob)
        expected = path.read_bytes()
        same = gzip.decompress(blob) == gzip.decompress(expected) if name.endswith(".gz") else blob == expected
        if not same:
            raise ValueError(f"{path}: inconsistent passive trial archive")
    print(f"{group} verified {identity['eligible']}/{identity['blocks']} supported hours, "
          f"{identity['blocks_sha256']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=GROUPS)
    parser.add_argument("--binary", type=Path, default=EXECUTABLE)
    parser.add_argument("--cache", type=Path, default=BUILD / "regime-history")
    parser.add_argument("--output", type=Path, default=TARGET)
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    output = args.cache if args.group == "pilot" else args.output
    results = collect(args.group, args.binary, args.cache, args.cache_only)
    record(args.group, *results, output, args.write)


if __name__ == "__main__":
    main()
