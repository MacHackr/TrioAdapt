"""TA-22. Synthetic trials, historical controls, independent forecast and discrete-search audit."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
import gzip
import io
from itertools import product
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

from analyze import RESULTS, dataset
from band_check import BINS, BLOCKS, TAPE, checked, replay, tables
from band_math import require
from campaign import BUILD, cases, write_atomic
from fork_runner import publish, table
from inference import HASH, load
from metrics import Case, LENGTH, SCENARIOS, parse, score
from prefix import HEADER, TZ, sha
from schedule_cases import validate_pair
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
OUTPUT = RESULTS / "TA22"
REVISION = "bc108aeaf366342a5e68abf3256641960dbf1c86"
PLANS = dict(pilot=20, freshS=160, freshH=320, primary=320, transfer=160, stress=256)
ARMS = ("adapt", "onlineBand", "staticBand")
SOURCES = ("BANDS.md", "BANDS_EVALUATION.md", "band_math.py", "band_check.py", "band_runner.py",
           "prefix.py", "metrics.py", "inference.py", "fork_runner.py", "campaign.py",
           "analyze.py", "schedule_cases.py", "sensor_runner.py")
SUFFIXES = ("-measurements.csv", "-audit.csv", "-cells.csv", "-signals.bin.gz")


def design(plan):
    if plan in ("pilot", "primary", "transfer", "stress"):
        jobs = [c for c in cases(plan, ["adapt"]) if plan != "pilot" or c.seed == 101]
    else:
        people = {"freshS": (1, 2), "freshH": (901, 902, 903, 904)}[plan]
        jobs = [Case("adapt", *x) for x in product(people, range(14101, 14109), SCENARIOS, ("fixed", "standard"))]
    require(len(set(jobs)) == len(jobs) == PLANS[plan])
    return jobs


def expanded(tasks, arms=ARMS):
    return [replace(case, arm=arm) for case in tasks for arm in arms]


def historical(plan):
    return None if plan in ("freshS", "freshH") else dataset(plan, "ablation")


def encode(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def unique(items):
    result = dict(items)
    require(len(result) == len(items), "Repeated field in TA-22 evidence")
    return result


def compare_inputs(case, values, controls):
    ordered = [values[t] for t in expanded([case])]
    require(len({r["stimuli"] for r in ordered}) == 1, f"{case.key}: incomparable stimulus")
    if controls is not None:
        for field in ("sha256", "stimuli"):
            require(controls[case][field] == values[case][field], f"{case.key}: historical {field} changed")


def parse_trial(case, raw, evidence, controls):
    record = json.loads(evidence, object_pairs_hook=unique)
    require(isinstance(record, dict) and record.keys() == set(ARMS[1:]))
    blank, *streams = raw.split(HEADER)
    require(not blank and len(streams) == 3)
    values, reports, cells, tapes = {}, [], [], []
    for key, text in zip(expanded([case]), streams, strict=True):
        data = HEADER+text
        require(data.endswith(b"\n") and text.count(b"\n") == LENGTH)
        values[key] = score(key, data)
        if key.arm != "adapt":
            report, tape = checked(key, parse(data), record[key.arm])
            row, group = tables(key, report)
            reports.append(row)
            cells.extend(group)
            tapes.append(tape)
    compare_inputs(case, values, controls)
    return list(values.values()), reports, cells, tapes


def signature(plan, digest, controls):
    require(HASH.fullmatch(digest))
    inputs = {path: sha((HERE/path).read_bytes()) for path in SOURCES}
    tasks = design(plan)
    match = sha(encode([controls[c]["sha256"] for c in tasks])) if controls is not None else None
    return dict(plan=plan, revision=REVISION, binary=digest, tz=TZ, inputs=inputs, historical=match,
                matrix=sha(encode([vars(c) for c in expanded(tasks)])), trials=len(tasks))


def prepare(args, controls):
    binary = args.program / "trio-bands"
    require((args.program/"revision").read_text().strip() == REVISION)
    spec = signature(args.plan, sha(binary.read_bytes()), controls)
    target = args.cache / args.plan
    target.mkdir(parents=True, exist_ok=True)
    name = "manifest.json"
    if not (target/name).exists():
        require(not any(target.iterdir()), "Unidentified TA-22 cache")
    publish(target, name, encode(spec))
    return binary, target, spec


def measure(binary, target, plan, task, controls, cache_only=False):
    path = target/(task.key+".gz")
    if path.exists():
        return (*parse_trial(task, *unpack(path.read_bytes()), controls), True)
    if cache_only:
        raise FileNotFoundError(path)
    command = [binary, plan, str(task.subject), str(task.seed), task.scenario, task.policy]
    result = subprocess.run(command, env={**os.environ, "TZ": TZ}, capture_output=True, timeout=300)
    if result.returncode:
        raise RuntimeError(f"{task.key}: {result.stderr[-600:].decode(errors='replace')}")
    measured = parse_trial(task, result.stdout, result.stderr, controls)
    write_atomic(path, pack(result.stdout, result.stderr))
    return (*measured, False)


def audit_cohort(values, tasks, controls):
    for task in tasks:
        compare_inputs(task, values, controls)
        if task.policy == "fixed":
            for key in expanded([task]):
                if task.scenario in SCENARIOS:
                    validate_pair(key, values)
                else:
                    require(values[key]["edits"] == 0)


def bundle(outputs, spec, audits, cells):
    return encode(dict(**spec, outputs={name: sha(data) for name, data in outputs.items()},
                       forecasts=sum(x["issued"] for x in cells), scored=sum(x["scored"] for x in cells),
                       steps=sum(x["total"] for x in audits), segments=sum(x["segments"] for x in audits)))


def execute(args):
    plan = args.plan
    tasks = design(plan)
    controls = historical(plan)
    binary, target, spec = prepare(args, controls)
    start = monotonic()
    measurements, reports, cells, tapes = [], [], [], []
    for i, task in enumerate(tasks, 1):
        try:
            records, audits, scores, signals, cached = measure(binary, target, plan, task, controls, args.cache_only)
        except Exception as exc:
            raise RuntimeError(f"TA-22 {plan}: {task.key}") from exc
        measurements.extend(records)
        reports.extend(audits)
        cells.extend(scores)
        tapes.extend(signals)
        if i <= 2 or i % 10 == 0:
            print(f"{plan} {i}/{len(tasks)} {monotonic()-start:.1f}s {task.key} "
                  f"{'cache' if cached else 'computed'}", flush=True)
    require(sha(binary.read_bytes()) == spec["binary"])
    require(spec == signature(plan, spec["binary"], controls))
    scratch = target/"measurements.csv"
    write_atomic(scratch, table(measurements))
    values = load(scratch, expanded(tasks))
    audit_cohort(values, tasks, controls)
    names = [plan+suffix for suffix in SUFFIXES]
    outputs = dict(zip(names, [scratch.read_bytes(), table(reports), table(cells),
                               gzip.compress(b"".join(tapes), compresslevel=5, mtime=0)], strict=True))
    manifest = bundle(outputs, spec, reports, cells)
    if args.write:
        args.output.mkdir(parents=True, exist_ok=True)
        for name, data in outputs.items():
            publish(args.output, name, data)
        publish(args.output, plan+".json", manifest)
    else:
        require((args.output/(plan+".json")).read_bytes() == manifest)
        for name, data in outputs.items():
            require((args.output/name).read_bytes() == data)
    print(f"{plan} {len(values)} simulations, {len(reports)*LENGTH} checked steps, {sha(manifest)}", flush=True)


def recheck(tasks, audit_csv, packed):
    raw = gzip.decompress(packed)
    keys = expanded(tasks, ARMS[1:])
    require(len(raw) == len(keys)*TAPE.size)
    rows = csv.DictReader(io.StringIO(audit_csv.decode()))
    reports, cells = [], []
    for i, (case, row) in enumerate(zip(keys, rows, strict=True)):
        forecast = replay(case.arm, raw[i*TAPE.size:(i+1)*TAPE.size])
        choices = {k: int(row[k]) for k in BINS+BLOCKS}
        summary, groups = tables(case, dict(forecast=forecast, choices=choices))
        reports.append(summary)
        cells.extend(groups)
    require(audit_csv == table(reports), "TA-22 signal clock, record order or counts do not match")
    return reports, cells


def verify(plan, folder=OUTPUT):
    """Repeat the forecast audit from the compressed observation tapes. Search verification needs --cache-only."""
    manifest = (folder/(plan+".json")).read_bytes()
    receipt = json.loads(manifest, object_pairs_hook=unique)
    controls, tasks = historical(plan), design(plan)
    spec = signature(plan, receipt["binary"], controls)
    names = [plan+suffix for suffix in SUFFIXES]
    outputs = {name: (folder/name).read_bytes() for name in names}
    values = load(folder/names[0], expanded(tasks))
    audit_cohort(values, tasks, controls)
    reports, cells = recheck(tasks, outputs[names[1]], outputs[names[3]])
    require(table(cells) == outputs[names[2]], "Stored forecast scores differ from reconstruction")
    require(manifest == bundle(outputs, spec, reports, cells), "Changed TA-22 receipt or input")
    print(f"{plan}: {len(values)} verified simulations, {receipt['scored']} rescored predictions, {sha(manifest)}")
    return values, reports, cells


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=PLANS)
    parser.add_argument("--program", type=Path, default=BUILD/"band-release")
    parser.add_argument("--cache", type=Path, default=BUILD/"bands")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true")
    group.add_argument("--verify", action="store_true", help="Audit stored forecast records without the raw Swift runs")
    args = parser.parse_args()
    if args.verify:
        verify(args.plan, args.output)
    else:
        execute(args)
