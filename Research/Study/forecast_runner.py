"""Run the two prespecified TA-04 development stages, checkpoint each candidate and export every count."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from campaign import PRODUCT, write_atomic, write_summary
from forecast_search import FIELDS, key, order, rank, shortlist, verify

HERE = Path(__file__).resolve().parent


def check_cache(work, source):
    work.mkdir(parents=True, exist_ok=True)
    binary, cache = work / "trio-study", work / "search-cache"
    cache.mkdir(exist_ok=True)
    if not binary.exists():
        shutil.copy2(source, binary)
    if binary.read_bytes() != source.read_bytes():
        raise ValueError("Cached binary changed. Use the original build or a fresh working directory")
    files = [binary, HERE / "FORECAST_SEARCH.md", HERE / "forecast_search.py", HERE / "forecast_runner.py"]
    manifest = json.dumps({p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}, indent=2, sort_keys=True) + "\n"
    path = work / "search-manifest.json"
    if not path.exists():
        if any(cache.iterdir()):
            raise ValueError("No matching manifest for pre-existing cache")
        write_atomic(path, manifest.encode())
    if path.read_text() != manifest:
        raise ValueError("Search inputs differ from the cache manifest")
    return binary, cache


def measure(binary, cache, index, stage, reference):
    path = cache / f"s{stage}-{index:03d}.json"
    if not path.exists():
        data = subprocess.check_output([binary, "forecast-search", str(index), str(stage)],
                                       env={**os.environ, "TZ": "Europe/Berlin"}, timeout=750)
        verify(json.loads(data), stage, index, reference)
        write_atomic(path, data)
    data = json.loads(path.read_bytes())
    verify(data, stage, index, reference)
    return data


def run_stage(binary, cache, jobs, stage, indices):
    start = time.monotonic()
    work = cache.parent
    reference = measure(binary, cache, -1, stage, None)
    base = verify(reference, stage, -1)
    results, ranking = {-1: reference}, []
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        tasks = [pool.submit(measure, binary, cache, i, stage, base) for i in indices]
        for j, task in enumerate(as_completed(tasks), 1):
            result = task.result()
            results[result["index"]] = result
            ranking.append(rank(result, base))
            if j == len(indices) or j % (16 if stage == 1 else 1) == 0:
                print(f"Stage {stage} | {j}/{len(indices)} | {time.monotonic()-start:.1f}s", flush=True)
    ranking.sort(key=order)
    counted = [{"index": idx, **{k: row[k] for k in FIELDS}} for idx in sorted(results)
               for row in sorted(results[idx]["rows"], key=key)]
    write_summary(work / f"stage{stage}-counts.csv", counted)
    write_summary(work / f"stage{stage}-ranking.csv", ranking)
    print(f"Stage {stage} | {len(counted)} rows | {sum(r['priority'] == '0' for r in ranking)} at P=0", flush=True)
    return ranking


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if not 1 <= args.jobs <= 8:
        parser.error("Choose between one and eight workers")
    work = args.output.resolve()
    binary, cache = check_cache(work, args.binary)
    one = run_stage(binary, cache, args.jobs, 1, range(513))
    two = run_stage(binary, cache, args.jobs, 2, shortlist(one))
    chosen = two[0]
    print(f"Selected {chosen['index']} | priority {chosen['priority']} | loss {chosen['score']:.9f}")


if __name__ == "__main__":
    main()
