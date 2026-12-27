"""TA-17. Extract only the dimensionless matched daily receipt differences."""
from __future__ import annotations

import argparse
from dataclasses import replace
from math import fsum, gcd, isclose, isfinite
from pathlib import Path
from time import monotonic

from campaign import BUILD
from fork_runner import publish, table
from metrics import DAY, LENGTH, START
from paired_evidence import evidence
from paired_runner import STAGES, fetch, matrix
from paired_tables import one
from paired_time import DIRECTIONS, EVENTS, PULSES
from prefix import HEADER, sha
from prefix_controls import signature
from prefix_series import encode
from schedule_cases import HERE, PLANS

ROOT = HERE.parent/"Results"/"TA17"
FOLDER = ROOT/"Measurements"
COMPONENTS = ("rate", "micro", "meal")
PERIOD = (LENGTH-START)//DAY
KEYS = ("arm", "subject", "seed", "scenario", "day")
FIELDS = (*KEYS, *COMPONENTS, "denominator")
# Indices of the maxima supported by BenchSignals.VirtualPump, in steps of 1/20.
LIMITS = (80, 60, 300)


def lattice(x, limit):
    if not isfinite(x) or not 0 <= x <= limit/20:
        raise ValueError("Invalid virtual receipt")
    ticks = round(20*x)
    if ticks > limit or abs(x-ticks/20) >= 1e-8:
        raise ValueError("Virtual receipt outside the supported lattice")
    return ticks


def components(line):
    """The rate booked at a tick, not an optional or repeated temporary-rate request."""
    _, r, m, e, paid = line.rsplit(b",", 4)
    rate, micro, meal, total = float(r), float(m), float(e), float(paid)
    if (not isfinite(total) or total < 0 or
            not isclose(rate/12+micro+meal, total, rel_tol=0, abs_tol=1e-10)):
        raise ValueError("Receipt components do not match the recorded total")
    return (lattice(rate, LIMITS[0]), 12*lattice(micro, LIMITS[1]),
            12*lattice(meal, LIMITS[2])), total


def days(data, source, original):
    if (sha(data) != source["sha256"] or source["sha256"] != original["sha256"]
            or source["stimuli"] != original["stimuli"] or source["policy"] != "fixed"
            or not data.startswith(HEADER) or data.count(b"\n") != LENGTH+1 or not data.endswith(b"\n")):
        raise ValueError("Missing or modified fixed-profile trajectory")
    lines = data.splitlines()[1+START:]
    if len(lines) != PERIOD*DAY:
        raise ValueError("Partial synthetic day")
    values, totals = [], []
    for day in range(PERIOD):
        booked = []
        for line in lines[day*DAY:(day+1)*DAY]:
            parts, total = components(line)
            booked.append(parts)
            totals.append(total)
        values.append(tuple(map(sum, zip(*booked, strict=True))))
    if (not isclose(fsum(totals)/PERIOD, original["daily_total"], rel_tol=0, abs_tol=1e-10)
            or not isclose(sum(map(sum, values))/(240*PERIOD), original["daily_total"],
                           rel_tol=0, abs_tol=1e-8)):
        raise ValueError("Archived average disagrees with virtual receipts")
    return values, sha(b"\n".join(lines[:DAY]))


def relative(observed, stable):
    if (len(stable) != 3 or len(observed) != 3
            or any(type(a) is not int or a < 0 for a in (*observed, *stable))):
        raise ValueError("Expected three nonnegative integer components")
    base = sum(stable)
    if not base:
        raise ValueError("Undefined difference against a zero control day")
    delta = [x-y for x, y in zip(observed, stable, strict=True)]
    scale = gcd(*delta, base)
    return dict(zip((*COMPONENTS, "denominator"), (k//scale for k in (*delta, base)), strict=True))


def read_pair(case, group, prior, fetch_case):
    raw = {}
    for event in ("stable", *EVENTS):
        target = replace(case, scenario=event)
        source = one(group, "sources", scenario=event, policy="fixed")
        raw[event] = days(fetch_case(target), source, prior[target])
    for step, pulse in zip(DIRECTIONS, PULSES, strict=True):
        if raw[step][1] != raw[pulse][1] or raw[step][0][0] != raw[pulse][0][0]:
            raise ValueError("The first 24 hours of the pulse and sustained change differ")
    return [dict(arm=case.arm, subject=case.subject, seed=case.seed, scenario=event, day=i,
                 **relative(a, b))
            for event in EVENTS for i, (a, b) in enumerate(zip(raw[event][0], raw["stable"][0], strict=True), 1)]


def record(plan, stage, receipt, size, content):
    files = ("ACTUATION.md", "actuation_measure.py", "paired_runner.py", "paired_evidence.py",
             "paired_tables.py", "paired_time.py", "prefix.py", "metrics.py")
    pump = HERE.parent.parent/"Trio/Sources/APS/TrioAdapt/BenchSignals.swift"
    return dict(plan=plan, stage=stage, paired_sha256=receipt, cases=size,
                fixed_curves=5*size, days=len(EVENTS)*PERIOD*size, virtual_pump=signature(pump),
                inputs={f: signature(HERE/f) for f in files}, csv_sha256=sha(content))


def save(folder, stem, files, write):
    if write:
        folder.mkdir(parents=True, exist_ok=True)
    for suffix, data in files.items():
        name = stem+suffix
        if write:
            publish(folder, name, data)
        if (folder/name).read_bytes() != data:
            raise ValueError(f"{name} differs from reconstruction")


def measure(plan, stage, write=False, cache=BUILD, folder=FOLDER):
    start = monotonic()
    groups, receipt = evidence(plan, stage)
    units, prior = matrix(plan, stage)
    if list(groups) != units:
        raise ValueError("TA-13 group or order mismatch")
    rows = []
    for i, case in enumerate(units, 1):
        try:
            rows.extend(read_pair(case, groups[case], prior, lambda c: fetch(plan, c, cache)))
        except Exception as exc:
            raise ValueError(f"{case.key}: day extraction failed") from exc
        if i % 32 == 0:
            print(plan, stage, i, "/", len(units), f"{monotonic()-start:.1f}s", flush=True)
    data = table(rows, FIELDS)
    receipt = record(plan, stage, receipt, len(units), data)
    if receipt["days"] != len(rows):
        raise ValueError("Incomplete day grid")
    save(folder, plan+"-"+stage, {".csv":data, ".json":encode(receipt)}, write)
    print(plan, stage, receipt["fixed_curves"], "validated curves,", len(rows), "paired days", flush=True)


def options():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--stage", choices=STAGES, default="controllers")
    parser.add_argument("--write", action="store_true")
    return parser


if __name__ == "__main__":
    parser = options()
    parser.add_argument("--cache", type=Path, default=BUILD)
    args = parser.parse_args()
    for current in args.plans:
        measure(current, args.stage, args.write, args.cache)
