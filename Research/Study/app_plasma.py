"""Build display-only model glucose bands for synthetic iPhone reference curves.

The controller never observes these bands. They are derived after each complete experiment.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import asdict, dataclass
import gzip
from hashlib import sha256
import io
import json
import math
from pathlib import Path

from analyze import RESULTS
from app_data import DESTINATION, FAMILIES, audit, block, indexes
from fork_runner import publish
from inference import INTERVALS, count_at
from metrics import START, parse
from original_replay import matrix
from prefix_series import encode

PLASMA = DESTINATION.with_name("TrioAdaptPlasma")
OUTPUT = RESULTS / "Exposure"
FORMAT = 1


def band(x):
    if not math.isfinite(x) or x <= 0:
        raise ValueError("Invalid model glucose")
    return 0 if x < 54 else 1 if x < 70 else 2 if x <= 180 else 3


def bands(readings):
    """Changes in the model's unrounded point value, never the within-step minimum."""
    out = []
    for i, value in enumerate(readings):
        code = band(value)
        if not out or out[-1][1] != code:
            out.append([i, code])
    return out


def reconstruct(changes, n=INTERVALS):
    """Require a compact, canonical run representation; reject truncated or overlapping keys."""
    if type(changes) is not list or not 1 <= len(changes) <= n:
        raise ValueError("Empty or too many model bands")
    result = []
    previous = None
    start = -1
    for row in changes:
        if type(row) is not list or len(row) != 2 or any(type(v) is not int for v in row):
            raise ValueError("Malformed transition")
        i, code = row
        if not (start < i < n and 0 <= code <= 3 and previous != code) or (start == -1 and i != 0):
            raise ValueError("Invalid transition")
        if previous is not None:
            result.extend([previous] * (i - start))
        start, previous = i, code
    result.extend([previous] * (n - start))
    return result


@dataclass(frozen=True)
class Overlap:
    both: int
    sensor_only: int
    model_only: int
    missing_low: int
    missing_other: int
    neither: int


def overlap(cgm, model, threshold):
    """Exclusive categories in minutes. A missing reading is never a negative test."""
    if threshold not in (54, 70) or len(cgm) != len(model):
        raise ValueError("Different clocks or unsupported threshold")
    codes = 1 if threshold == 54 else 2
    counts = Counter((None if x is None else x < threshold, y < codes) for x, y in zip(cgm, model, strict=True))
    return Overlap(*(counts[k] * 5 for k in (
        (True, True), (True, False), (False, True), (None, True), (None, False), (False, False)
    )))


def archive(raw, trace):
    if sha256(raw).hexdigest() != trace["sha256"]:
        raise ValueError("Reference did not produce the archived sensor curve")
    items = parse(raw)[START:]
    if [x["cgm"] for x in items] != trace["cgm"]:
        raise ValueError("Misaligned archived sensor curve")
    return dict(sha256=trace["sha256"], changes=bands(x["plasma"] for x in items))


def verify(trace, projection, expected):
    if (set(projection) != {"sha256", "changes"}
            or projection["sha256"] != trace["sha256"] or projection["sha256"] != expected["sha256"]):
        raise ValueError("Mismatched or modified trace identity")
    model = reconstruct(projection["changes"])
    if len(model) != len(trace["cgm"]):
        raise ValueError("Incomplete sensor or model series")
    freq = Counter(model)
    if (freq[0] != count_at(expected["plasma_tbr54"], INTERVALS)
            or freq[0]+freq[1] != count_at(expected["plasma_tbr70"], INTERVALS)
            or freq[2] != count_at(expected["plasma_tir"], INTERVALS)
            or freq[3] != count_at(expected["plasma_tar180"], INTERVALS)):
        raise ValueError("Model band counts differ from the original experiment")
    rows = []
    for threshold in (70, 54):
        items = overlap(trace["cgm"], model, threshold)
        if (sum(asdict(items).values()) != INTERVALS * 5 or
                items.model_only + items.both + items.missing_low !=
                5 * count_at(expected[f"plasma_tbr{threshold}"], INTERVALS)):
            raise ValueError("Clock mismatch")
        rows.append(dict(threshold=threshold, **asdict(items)))
    return rows


def canonical(obj):
    return (json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def materialize(data, path, write):
    if path.is_symlink():
        raise ValueError("Unexpected projection symlink")
    if write:
        publish(path.parent, path.name, data)
    if path.read_bytes() != data:
        raise ValueError(f"{path}: noncanonical or mismatched content")


def pack(plan, subject, seed, rows, raw_cache=None, write=False):
    if write and raw_cache is None:
        raise ValueError("Generating projections requires raw data")
    code, revision, _ = FAMILIES[plan]
    name = f"{code}-{subject}-{seed}"
    sensor_file = DESTINATION / (name + ".json")
    sensor = sensor_file.read_bytes()
    audit(sensor, plan, subject, seed, rows)
    traces = json.loads(sensor)["cases"]
    target = PLASMA / (name + "-zones.json")
    tasks = block(plan, subject, seed)
    if raw_cache is not None:
        additions = {}
        for label, case in tasks.items():
            raw = gzip.decompress((raw_cache / "traces" / (case.key + ".csv.gz")).read_bytes())
            additions[label] = archive(raw, traces[label])
    else:
        additions = json.loads(target.read_bytes())["cases"]
    if additions.keys() != tasks.keys():
        raise ValueError("Incorrect projection keys")
    entries = []
    for label, case in tasks.items():
        fields = verify(traces[label], additions[label], rows[case])
        for info in fields:
            entries.append(dict(subject=subject, seed=seed, scenario=case.scenario, policy=case.policy,
                                sha256=rows[case]["sha256"], **info))
    payload = canonical(dict(format=FORMAT, pack=name, revision=revision, cases=additions))
    materialize(payload, target, write)
    return entries, {target.name: sha256(payload).hexdigest()}, {sensor_file.name: sha256(sensor).hexdigest()}


def run(plan, raw=False, write=False):
    if write and not raw:
        raise ValueError("Cannot write without raw data")
    data, full = indexes(plan)
    if not full:
        raise ValueError(f"{plan}: complete reference required")
    if write:
        PLASMA.mkdir(exist_ok=True)
        OUTPUT.mkdir(exist_ok=True)
    records, projections, sensors = [], {}, {}
    for subject, seed in sorted({(x.subject, x.seed) for x in data}):
        rows, hashes, originals = pack(plan, subject, seed, data, FAMILIES[plan][2] if raw else None, write)
        records.extend(rows)
        projections.update(hashes)
        sensors.update(originals)
    if len(records) != 2 * len(data):
        raise ValueError("Incomplete threshold set")
    file = plan + "-plasma.csv"
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=tuple(records[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    payload = output.getvalue().encode()
    source = RESULTS / matrix(plan, "trio")[0]
    receipt = dict(format=FORMAT, plan=plan, cases=len(data), sensors=sensors, projections=projections,
                   source_sha256=sha256(source.read_bytes()).hexdigest(),
                   outputs={file: sha256(payload).hexdigest()})
    materialize(payload, OUTPUT / file, write)
    materialize(encode(receipt), OUTPUT / (plan + "-plasma.json"), write)
    print(f"{plan}: {len(data)} curves and {len(projections)} model band files verified", flush=True)
    return len(data), projections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*FAMILIES, "all"))
    parser.add_argument("--raw", action="store_true", help="Recompute from the original full raw trajectories")
    parser.add_argument("--write", action="store_true", help="Publish a complete plan from raw data")
    args = parser.parse_args()
    if args.plan == "all":
        if args.write:
            parser.error("Use individual plans to write")
        total, files = 0, set()
        for plan in FAMILIES:
            n, hashes = run(plan, raw=args.raw)
            total += n
            files.update(hashes)
        actual = {p.name for p in PLASMA.iterdir() if p.suffix == ".json"}
        if total != 1016 or len(files) != 96 or files != actual:
            raise ValueError("Invalid complete model archive")
    else:
        run(args.plan, raw=args.raw or args.write, write=args.write)


if __name__ == "__main__":
    main()
