"""Bundle the exact paired phone views. No interpolated readings or new controller runs."""
from __future__ import annotations

import argparse
import base64
import csv
import gzip
import io
import json
import math
from pathlib import Path
import re

from files import RESULTS, RESOURCES, ROOT, deliver, encode, read, require, sha

INPUT = RESULTS / "TA24"
FAMILIES = {
    # original source prefix, displayed learning arm, study size, number of profile and seed combinations
    "primary": ("TA01", "adapt", 320, 32),
    "transfer": ("TA03", "adapt", 160, 16),
    "validation": ("TA04", "combined", 80, 8),
    "coordination": ("TA07", "memory", 80, 8),
    "offset": ("TA11", "regime", 80, 8),
    "cadence": ("TA05", "combined", 40, 8),
    "stress": ("TA01", "adapt", 256, 16),
}
STEPS, DAY = 1728, 288
GEN = ROOT / "Trio/Sources/APS/TrioAdapt/Generated"


def start_minute(plan, subject, seed):
    if plan in ("primary", "stress"):
        return 0
    if plan == "transfer":
        # Same rotation as TransferTrial.offsetHours.
        return 60*((3*(subject-101)+(12 if seed == 8102 else 0)) % 24)
    file, field, first = {
        "coordination": ("MealProfiles", "mealMinutes", 301),
        "offset": ("OffsetProfiles", "offsetMinutes", 401),
    }.get(plan, ("ForecastProfiles", "changeMinutes", 201))
    source = read(GEN / (file+".swift")).decode()
    match = re.findall(r"static let "+field+r" = (\[[0-9, ]+\])", source)
    require(len(match) == 1, "Changed start times in the app")
    values = json.loads(match[0])
    require(0 <= subject-first < len(values), "Unknown subject")
    return values[subject-first]


def compact(sequence):
    return [[i, x] for i, x in enumerate(sequence) if not i or x != sequence[i-1]]


def expand(changes, n=STEPS):
    require(changes and changes[0][0] == 0, "Missing first sample")
    result = []
    for (start, value), end in zip(changes, [x[0] for x in changes[1:]] + [n], strict=True):
        require(type(start) is int and 0 <= start < end <= n, "Invalid timeline")
        result.extend([value]*(end-start))
    require(compact(result) == changes, "Redundant time marker")
    return result


def pack(value):
    raw = encode(value).encode("ascii")
    stream = io.BytesIO()
    with gzip.GzipFile(fileobj=stream, mode="wb", compresslevel=6, mtime=0) as archive:
        archive.write(raw)
    compressed = stream.getvalue()
    require(gzip.decompress(compressed) == raw, "Archive round-trip failed")
    return base64.b64encode(compressed).decode("ascii")


def checked(data, mapping, key):
    require(sha(data) == mapping[key], "Unexpected digest for "+key)
    return data


def prepare(item):
    require(len(item["cgm"]) == len(item["factors"]) == STEPS, "Expect six days")
    require(all(x is None or type(x) is int and 39 <= x <= 400 for x in item["cgm"]), "Invalid CGM")
    require(all(math.isfinite(x) and x > 0 for x in [item["preFactor"], *item["factors"]]), "Invalid factor")
    require(item["edits"] == sorted(set(item["edits"])) and
            all(0 < i < STEPS and i % DAY == 0 for i in item["edits"]), "Unexpected edit clock")
    require(re.fullmatch("[0-9a-f]{64}", item["sha256"]), "Missing trial digest")
    changes = compact(item["factors"])
    require(expand(changes) == item["factors"], "Factor compression changed samples")
    return {**item, "factors": changes}


def zones(record, signal):
    if signal == "model":
        values = expand(record["changes"])
        require(all(type(x) is int and x in range(4) for x in values), "Invalid model interval")
        return values
    return [None if x is None else 0 if x < 54 else 1 if x < 70 else 2 if x <= 180 else 3 for x in record["cgm"]]


def compare(table, a, b, identity):
    # Every cell of the four-by-four zone table, 6 individual days and the whole run, both signals.
    for signal in ("sensor", "model"):
        x, y = zones(a, signal), zones(b, signal)
        days = [[0]*17 for _ in range(7)]
        for tick, (learner, original) in enumerate(zip(x, y, strict=True)):
            require((learner is None) == (original is None), "Inconsistent interruptions")
            cell = 16 if learner is None else 4*original+learner
            days[0][cell] += 5
            days[tick//DAY+1][cell] += 5
        for day, expected in enumerate(days):
            key = identity+(signal, day)
            row = table.pop(key)
            saved = [int(row[f"m{i}{j}_min"]) for i in range(4) for j in range(4)] + [int(row["missing_min"])]
            require(expected == saved, f"Zone discrepancy {key}")


def build(plan, source=INPUT):
    prefix, arm, n, profiles = FAMILIES[plan]
    record = read(source / (plan+".json"))
    proof = json.loads(record)
    require((proof["format"], proof["plan"], proof["arm"], proof["cases"], proof["rows"])
            == (1, plan, arm, n, 14*n), "Incomplete or different study")
    inputs, outputs = proof["inputs"], proof["outputs"]
    for name in inputs:
        if "/" in name:
            path = RESULTS / name
            require(path.resolve().is_relative_to(RESULTS.resolve()), "Invalid input path")
            checked(read(path), inputs, name)
    def get(name):
        return checked(read(source/name), outputs, name)
    get(plan+"-groups.csv")
    comparison = csv.DictReader(io.StringIO(get(plan+"-pairs.csv").decode()))
    table = {}
    for row in comparison:
        key = (int(row["subject"]), int(row["seed"]), row["scenario"], row["policy"], row["signal"], int(row["day"]))
        require(key not in table and (row["arm"], row["plan"]) == (arm, plan), "Duplicate or mismatched trial")
        table[key] = row
    require(len(table) == n*14, "Incomplete clock table")
    learned = json.loads(gzip.decompress(get(plan+"-learner.json.gz")))
    require((learned["arm"], learned["plan"], learned["format"]) == (arm, plan, 1), "Wrong learner")
    cases, clocks = {}, {}
    readings = sorted({key[:2] for key in table})
    require(len(readings) == profiles and len(learned["cases"]) == n, "Incomplete comparison")
    for subject, seed in readings:
        name = f"{prefix}-{subject}-{seed}"
        signal_name, zone_name = name+".json", name+"-zones.json"
        original = json.loads(checked(read(RESOURCES/"TrioAdapt"/signal_name), inputs, signal_name))
        model = json.loads(checked(read(RESOURCES/"TrioAdaptPlasma"/zone_name), inputs, zone_name))
        require((original["subject"], original["seed"], model["pack"]) == (subject, seed, name)
                and model["revision"] == original["revision"] and model["cases"].keys() == original["cases"].keys(),
                "Wrong phone pack")
        key = f"{subject:03}/{seed}"
        cases[key] = {}
        clocks[key] = start_minute(plan, subject, seed)
        for event, b in original["cases"].items():
            scenario, policy = event.split("-")
            ident = f"{arm}-{subject}-{seed}-{event}-2304-nominal"
            a = learned["cases"].pop(ident)
            plasma = model["cases"][event]
            require(b["sha256"] == plasma["sha256"], "Model and CGM from different original trials")
            b = {**b, "changes": plasma["changes"]}
            compare(table, a, b, (subject, seed, scenario, policy))
            cases[key][event] = pack([prepare(a), prepare(b)])
    require(not learned["cases"] and not table, "Missing phone cases")
    return dict(plan=plan, arm=arm, pairs=n, receipt=sha(record), start=clocks, cases=cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=[*FAMILIES, "all"])
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    require("all" not in args.plans or args.plans == ["all"], "Specify all once")
    for plan in FAMILIES if args.plans == ["all"] else args.plans:
        deliver(plan+".js", "curves_"+plan, build(plan), write=args.write)


if __name__ == "__main__":
    main()
