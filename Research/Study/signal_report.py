"""TA-27. Compare first hits with persistence in fixed-profile TA-01 and TA-03."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from dataclasses import replace
import io
import json

from app_plasma import canonical, materialize
from clock_report import FOLDER as CLOCKS, original_clocks, read_pack, verify_record
from exposure import RESULTS, digest, matrix, read, source, table
from signal_persistence import EVENTS, clock, joint, require

FOLDER = RESULTS / "TA27"
SIZES = {"primary": 32, "transfer": 16}
ARMS = ("adapt", "trio")
KEYS = ("hit", "by24", "by48", "holds24to48", "holds24toEnd", "holds48toEnd", "relapse",
        "last", "losses", "transitions", "pulse_then_return", "pulse_then_hold")


def input_bytes(path, inputs):
    require(path.is_file() and not path.is_symlink(), "Missing or linked data")
    data = path.read_bytes()
    inputs[path.relative_to(RESULTS).as_posix()] = digest(data)
    return data


def select(path, inputs, wanted):
    data = input_bytes(path, inputs)
    result = {}
    for row in csv.DictReader(io.StringIO(data.decode())):
        if wanted(row):
            key = int(row["subject"]), int(row["seed"]), row["scenario"]
            require(key not in result, "Duplicate TA-15 or TA-16 row")
            result[key] = row
    return result


def sources(plan, inputs):
    spec = matrix(plan, "trio")
    ref = read(RESULTS, spec, inputs)
    candidates = read(RESULTS, source(plan), inputs)
    original = original_clocks(plan, spec[1], ref, inputs)
    match = {c: replace(c, arm="adapt") for c in spec[1]}
    receipt = json.loads(input_bytes(CLOCKS/(plan+".json"), inputs))
    name = plan+"-learner.json.gz"
    data = input_bytes(CLOCKS/name, inputs)
    require(receipt["outputs"][name] == digest(data) and all(inputs[k] == v for k, v in receipt["inputs"].items()),
            "TA-24 requested different sources")
    learned = read_pack(data, plan, match.values())
    rows, stimuli = defaultdict(dict), {}
    for c, t in match.items():
        a = learned[t.key]
        verify_record(a, t, candidates[t])
        if c.policy != "fixed":
            continue
        key = c.subject, c.seed, c.scenario
        require(key not in stimuli and ref[c]["stimuli"] == candidates[t]["stimuli"], "Wrong paired history")
        stimuli[key] = ref[c]["stimuli"]
        for arm, record in (("adapt", a), ("trio", original[c])):
            rows[c.subject, c.seed, arm][c.scenario] = record
    units = sorted({(s, z) for s, z, _ in rows})
    require(len(units) == SIZES[plan] and len(rows) == 2*len(units) and len(stimuli) == 5*len(units),
            "Wrong fixed cohort size")
    return units, rows, stimuli


def checks(plan, inputs, stimuli):
    goals = select(RESULTS/"TA15"/"Analysis"/(plan+"-trio-cases.csv"), inputs,
                   lambda x: x["method"] == "adapt" and x["reference"] == "trio")
    require(goals.keys() == stimuli.keys() and all(goals[k]["stimuli"] == stimuli[k] for k in goals),
            "Mismatched TA-15 units")
    limits = {}
    for arm, series in (("adapt", "controllers"), ("trio", "trio")):
        subset = select(RESULTS/"TA16"/f"{plan}-{series}-signals.csv", inputs,
                        lambda x: x["arm"] == arm and x["policy"] == "fixed")
        require(subset.keys() == {k for k in goals if k[-1] != "stable"}
                and all(subset[k]["stimuli"] == stimuli[k] for k in subset), "Mismatched TA-16 units")
        limits[arm] = subset
    return goals, limits


def binary(row, field):
    require(row[field] in ("1", "0"), "Invalid indicator")
    return int(row[field])


def concordance(key, arm, clocks, goals, limits):
    scenario = key[-1]
    if scenario == "stable":
        expected = 1-max(clocks["stable", d]["hit"] for d in ("up", "down"))
    else:
        term = "up" if scenario.lower().endswith("up") else "down"
        hit = clocks[scenario, term]
        bound = limits[arm][key]
        require((None if bound["response_tick"] == "" else int(bound["response_tick"])) == hit["first_tick"]
                and binary(bound, "by24") == hit["by24"] and binary(bound, "by_end") == hit["hit"],
                "TA-16 clock differs")
        expected = hit["by24"]
        if scenario.startswith("pulse"):
            expected *= clocks[scenario, "return"]["by24"]
    require(binary(goals[key], "signal" if arm == "adapt" else "reference_signal") == expected,
            "TA-15 signal differs")


def totals(rows, fields):
    result = {}
    for field in fields:
        values = [r[field] for r in rows if r[field] is not None]
        require(len(values) in (0, len(rows)), "Mixed eligibility in a cell")
        result[field] = sum(values) if values else None
    return result


def build(plan, write=False):
    inputs = {}
    units, data, stimuli = sources(plan, inputs)
    goals, limits = checks(plan, inputs, stimuli)
    rows, cases, groups, summaries = [], [], [], []
    for arm in ARMS:
        bins = defaultdict(list)
        for s, z in units:
            records = data[s, z, arm]
            clocks = clock(records)
            for event in EVENTS:
                concordance((s, z, event), arm, clocks, goals, limits)
            glucose = {d: {k: binary(goals[s, z, d], k) for k in ("six", "goal")} for d in ("up", "down")}
            summary = joint(clocks, glucose if arm == "adapt" else None)
            cases.append(dict(plan=plan, arm=arm, subject=s, seed=z, **summary))
            for (event, direction), entry in clocks.items():
                key = s, z, event
                accessible = initial = returned = held = None
                if event in ("up", "down"):
                    accessible = int(all(binary(limits[a][key], "accessible") for a in ARMS))
                if direction == "return":
                    initial = clocks[event, "up" if event == "pulseUp" else "down"]["hit"]
                    returned = initial*entry["by24"]
                    held = initial*entry["holds24toEnd"]
                row = dict(plan=plan, arm=arm, subject=s, seed=z, scenario=event, direction=direction,
                           stimuli=stimuli[key], pre=records[event]["preFactor"], both_accessible=accessible,
                           **entry, prior_hit=initial, pulse_then_return=returned, pulse_then_hold=held)
                rows.append(row)
                bins["all", event, direction].append(row)
                if accessible:
                    bins["accessible", event, direction].append(row)
        for (subset, event, direction), cell in sorted(bins.items()):
            groups.append(dict(plan=plan, arm=arm, subset=subset, scenario=event, direction=direction,
                               n=len(cell), **totals(cell, KEYS)))
        selected = [r for r in cases if r["arm"] == arm]
        summaries.append(dict(plan=plan, arm=arm, n=len(selected), **totals(selected, summary.keys())))
    require(len(rows) == SIZES[plan]*16 and len(groups) == 20, "Missing eligible rows")
    outputs = {plan+"-"+k+".csv": table(v) for k, v in
               (("clocks", rows), ("cases", cases), ("groups", groups), ("joint", summaries))}
    receipt = dict(format=1, plan=plan, n=len(units), inputs=inputs, outputs={k: digest(v) for k, v in outputs.items()})
    if write:
        FOLDER.mkdir(exist_ok=True)
    for name, payload in outputs.items():
        materialize(payload, FOLDER/name, write)
    materialize(canonical(receipt), FOLDER/(plan+".json"), write)
    print(f"{plan}: {len(units)} paired units, {len(rows)} clocks, {len(groups)} groups verified.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*SIZES, "all"))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plan in SIZES if args.plan == "all" else (args.plan,):
        build(plan, args.write)


if __name__ == "__main__":
    main()
