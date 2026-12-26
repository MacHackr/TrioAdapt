"""Resumable TA-06b measurement. One compressed cache entry holds every route of one study case."""
import argparse
from dataclasses import asdict
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
from time import monotonic

from analyze import RESULTS, dataset
from campaign import PRODUCT, write_atomic, write_summary
from sensor import PLANS, TRACES, audit, sources


def prepare(folder, binary, plan, planned):
    folder.mkdir(parents=True, exist_ok=True)
    executable = folder / "trio-study"
    if not executable.exists():
        shutil.copy2(binary, executable)
    if executable.read_bytes() != binary.read_bytes():
        raise ValueError("Binary does not match the cache")
    here = Path(__file__).parent
    dependencies = (executable, here / "SENSOR.md", here / "sensor.py")
    identity = {p.name: sha256(p.read_bytes()).hexdigest() for p in dependencies}
    content = json.dumps({"hashes": identity, "plan": plan, "cases": [asdict(c) for c in planned],
                          "tz": "Europe/Berlin"}, indent=2, sort_keys=True).encode()
    manifest = folder / (plan + ".json")
    cache = folder / plan
    if not manifest.exists():
        if cache.exists() and any(cache.iterdir()):
            raise ValueError("Missing manifest for existing cache")
        write_atomic(manifest, content)
    if manifest.read_bytes() != content:
        raise ValueError("Case matrix, scorer or protocol changed")
    cache.mkdir(exist_ok=True)
    return executable, cache, identity


def pack(raw, evidence):
    return gzip.compress(len(raw).to_bytes(8, "little") + raw + evidence, compresslevel=2, mtime=0)


def unpack(blob):
    payload = gzip.decompress(blob)
    boundary = int.from_bytes(payload[:8], "little") + 8
    if not 8 < boundary < len(payload):
        raise ValueError("Invalid cache boundary")
    return payload[8:boundary], payload[boundary:]


def measure(executable, cache, plan, case, expected, require_cache):
    path = cache / (case.key + ".gz")
    if path.exists():
        raw, evidence = unpack(path.read_bytes())
        return audit(plan, case, raw, evidence, expected), True
    if require_cache:
        raise FileNotFoundError(path)
    command = [executable, "sensor", case.arm, str(case.subject), str(case.seed), case.scenario]
    result = subprocess.run(command, env={**os.environ, "TZ": "Europe/Berlin"}, capture_output=True, timeout=300)
    if result.returncode:
        raise RuntimeError(f"{case.key}: {result.stderr[-600:].decode(errors='replace')}")
    summary = audit(plan, case, result.stdout, result.stderr, expected)
    write_atomic(path, pack(result.stdout, result.stderr))
    return summary, False


def execute(args, plan):
    planned = sources(plan)
    executable, cache, identity = prepare(args.cache, args.binary, plan, planned)
    expected = dataset(plan, "combined")
    start = monotonic()
    print(plan, len(planned), "cases", identity, flush=True)
    table, hits = [], 0
    for i, case in enumerate(planned, 1):
        try:
            rows, cached = measure(executable, cache, plan, case, expected[case]["sha256"], args.cache_only)
        except Exception as error:
            raise RuntimeError(f"Failed at {case.key}") from error
        table.extend(rows)
        hits += int(cached)
        if i == 1 or i % 10 == 0:
            print(f"{plan}: {i}/{len(planned)} | {monotonic()-start:.1f}s | "
                  f"{len(table)} verified histories | {hits} cache entries", flush=True)
    if len(table) != len(planned) * len(TRACES) or identity != prepare(args.cache, args.binary, plan, planned)[2]:
        raise ValueError("Inputs changed or missing trajectories")
    args.output.mkdir(parents=True, exist_ok=True)
    path = args.output / ("sensor-" + plan + ".csv")
    verified = args.cache / path.name
    write_summary(verified, table)
    if path.exists() and path.read_bytes() != verified.read_bytes():
        raise ValueError("Destination exists with different records")
    if not path.exists():
        write_atomic(path, verified.read_bytes())
    print(path.name, sha256(path.read_bytes()).hexdigest(), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plans", nargs="+", choices=PLANS, default=PLANS)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--cache-only", action="store_true", help="Require a complete cache and verify every observation again")
    parser.add_argument("--output", type=Path, default=RESULTS / "TA06")
    args = parser.parse_args()
    for plan in args.plans:
        execute(args, plan)


if __name__ == "__main__":
    main()
