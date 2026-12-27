"""Second TA-17 calculation. No use of actuation_measure, actuation_tables or actuation_analysis."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
from fractions import Fraction
from itertools import product
import json
from math import gcd, isclose
from pathlib import Path
from statistics import median

import numpy as np

from campaign import BUILD
from metrics import DAY, LENGTH, START
from paired_contrasts import comparisons
from paired_evidence import evidence
from paired_runner import STAGES, fetch, methods
from paired_time import EVENTS, PULSES
from prefix import sha
from prefix_controls import signature
from regime_selection import signature as check_files
from schedule_cases import HERE, PLANS, conditions

ROOT = HERE.parent/"Results/TA17"
CHANNELS = ("rate", "micro", "meal")
COUNTS = ("initial_factor", "initial_amount", "factor", "amount", "cgm",
          "unresolved", "relapse", "by1", "by2", "by3")
PARTS = ("total", *CHANNELS)
DAYS = range(1, 7)
DOUBLES = ("total", *CHANNELS, "met", "opposite", "cancellation")
OBS = ("cgm_inside", "cgm_below70", "cgm_below54", "rescues")
ZONES = (*OBS, *("stable_"+x for x in OBS))
KEYS = ("arm", "subject", "seed", "scenario", "day")
SOURCES = {"ACTUATION.md", "actuation_measure.py", "paired_runner.py", "paired_evidence.py",
           "paired_tables.py", "paired_time.py", "prefix.py", "metrics.py"}
REPORTS = {"ACTUATION.md", "actuation_measure.py", "actuation_tables.py", "actuation_analysis.py",
           "paired_evidence.py", "paired_tables.py", "paired_contrasts.py", "schedule_cases.py"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify_inputs(rec, names):
    require(rec["inputs"] == {k:signature(HERE/k) for k in names}, "Source fingerprints changed")


def load(path):
    with path.open(newline="") as src:
        reader = csv.DictReader(src)
        require(reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames), "Bad header")
        rows = list(reader)
        require(rows and all(None not in row and None not in row.values() for row in rows), "Partial table")
        return rows


def alternate_totals(raw, digest):
    """Alternate path using four columns, vectorized sums and rounding only after each day."""
    require(sha(raw) == digest, "Changed raw bytes")
    data = raw.splitlines()[1:]
    require(len(data) == LENGTH, "Incomplete trace")
    tail = b",".join(b",".join(row.rsplit(b",",4)[1:]) for row in data[START:])
    x = np.fromstring(tail, dtype=np.float64, sep=",").reshape(6, DAY, 4)
    require(np.isfinite(x).all() and (x >= 0).all(), "Invalid virtual entry")
    lattice = 20*x[:,:,:3]
    require(np.max(np.abs(lattice-np.rint(lattice))) < 2e-7, "Off-grid projected values")
    require((lattice <= [80,60,300]).all(), "Out-of-bounds virtual channel")
    measured = x.sum(axis=1)*[20.,240.,240.,240.]
    rounded = np.rint(measured).astype(np.int64)
    require(np.max(np.abs(rounded-measured)) < 1e-5, "Invalid daily precision")
    require((rounded[:,:3].sum(axis=1) == rounded[:,3]).all(), "Totals mismatch")
    return rounded[:,:3]


def raw_ratios(cache, plan, c, group):
    result = {}
    archived = {}
    for r in group["sources"]:
        if r["policy"] == "fixed":
            s = r["scenario"]
            archived[s] = alternate_totals(fetch(plan, replace(c,scenario=s), cache), r["sha256"])
    stable = archived["stable"]
    for s in EVENTS:
        for i, vector in enumerate(archived[s]-stable):
            result[s,i+1] = tuple(Fraction(int(x), int(stable[i].sum())) for x in vector)
    return result


def compare_rows(rows, ideal, label):
    require(len(rows) == len(ideal), label+" count changed")
    for i, (actual, expected) in enumerate(zip(rows, ideal, strict=True)):
        require(actual.keys() == expected.keys(), f"{label} columns, row {i}")
        for key, x in expected.items():
            value = actual[key]
            if x is None:
                same = value == ""
            elif isinstance(x,(float,Fraction)):
                same = isclose(float(value), float(x), abs_tol=1e-11, rel_tol=0.)
            else:
                same = value == str(x)
            require(same, f"{label}/{i}/{key}: {value!r} != {x!r}")


def receipt(plan, stage, cache):
    base = ROOT/"Measurements"/(plan+"-"+stage)
    proof, path = base.with_suffix(".json"), base.with_suffix(".csv")
    meta = json.loads(proof.read_bytes())
    histories, source = evidence(plan, stage)
    verify_inputs(meta, SOURCES)
    require((meta["plan"],meta["stage"],meta["paired_sha256"],meta["csv_sha256"])
            == (plan, stage, source, signature(path)), "Detached receipt manifest")
    require(meta["virtual_pump"] == signature(HERE.parent.parent/"Trio/Sources/APS/TrioAdapt/BenchSignals.swift"),
            "Virtual pump source changed")
    rows = load(path)
    require(meta["cases"] == len(histories) and meta["fixed_curves"] == 5*len(histories)
            and meta["days"] == len(rows) == 24*len(histories), "Incomplete receipts")
    table, cursor = {}, iter(rows)
    for c, group in histories.items():
        data = {}
        direct = raw_ratios(cache, plan, c, group) if cache else None
        for s, d in product(EVENTS,DAYS):
            row = next(cursor)
            require(tuple(row) == (*KEYS,*CHANNELS,"denominator"), "Column mismatch")
            require(tuple(row[k] for k in KEYS) == (c.arm,str(c.subject),str(c.seed),s,str(d)), "Offset day")
            numbers = tuple(int(row[x]) for x in CHANNELS)
            divisor = int(row["denominator"])
            require(divisor > 0 and gcd(divisor,*numbers) == 1, "Noncanonical quotient")
            parts = tuple(Fraction(k,divisor) for k in numbers)
            require(sum(min(0,k) for k in parts) >= -1, "Infeasible difference")
            if direct:
                require(direct[s,d] == parts, "Independent daily totals disagree")
            data[s,d] = parts
        require(data["up",1] == data["pulseUp",1] and data["down",1] == data["pulseDown",1],
                "Pulse day is not an exact match")
        table[c.arm,c.subject,c.seed] = data, group
    return table, signature(proof)


def timing(days, group, event):
    pulse = event in PULSES
    direction = -1 if event.lower().endswith("down") else 1
    amounts = [sum(days[event,t]) for t in DAYS]
    pass0 = int(direction*amounts[0] >= Fraction(1,8))
    flags = ([abs(x) <= Fraction(1,10) for x in amounts[1:]] if pulse else
             [direction*x >= Fraction(1,8) for x in amounts])
    factors, = [r for r in group["factors"] if r["scenario"] == event]
    sensor, = [r for r in group["distances"] if r["scenario"] == event and r["limit"] == 10 and r["level"] == "cgm"]
    def hit(t):
        return int(t is not None and 5*t <= 24*60)
    first = next((i+1 for i, v in enumerate(flags) if v), None)
    held = next((i+1 for i in range(len(flags)) if all(flags[i:])), None)
    return dict(initial_factor=hit(factors["twin_response"]), initial_amount=pass0,
                factor=hit(factors["twin_return" if pulse else "twin_response"]),
                amount=int(flags[0]), cgm=hit(sensor["permanent"]),
                first=first, permanent=held, unresolved=int(not flags[-1]),
                relapse=int(any(a and not b for a,b in zip(flags,flags[1:]))),
                **{f"by{i}":int(all(flags[i-1:])) for i in (1,2,3)})


def day_data(days, group, s, t):
    parts = days[s,t]
    amount = sum(parts)
    post = s in PULSES and t > 1
    direct = -amount if s.lower().endswith("down") else amount
    zone = [r for r in group["blocks"] if r["scenario"] == s and r["end"] <= DAY*t and r["end"] > DAY*(t-1)]
    require(len(zone) == 4, "Wrong sensor day")
    out = {k:sum(r[k] for r in zone) for k in ZONES}
    out.update(zip(PARTS,(amount, *parts),strict=True))
    out.update(met=int(abs(amount) <= Fraction(1,10) if post else direct >= Fraction(1,8)),
               opposite=None if post else int(direct < 0),
               cancellation=int(sum(map(abs, parts)) != abs(amount)))
    return out


def frequency(records, pulse):
    data = dict(n=len(records))
    for k in COUNTS:
        data[k] = sum(r[k] for r in records)
    for k in ("first","permanent"):
        complete = [r[k] for r in records if r[k]]
        data[k+"_n"] = len(complete)
        data[k+"_median_complete"] = float(median(complete)) if complete else None
    for prefix, keys in (("initial_", ("initial_factor","initial_amount")), ("",("factor","amount","cgm"))):
        for bits in product((0,1), repeat=len(keys)):
            name = prefix+"".join(letter+str(bit) for letter,bit in zip("fag",bits))
            data[name] = sum(all(row[k] == b for k,b in zip(keys,bits,strict=True)) for row in records)
    for name in ("amount","unresolved","relapse"):
        data["after_hit_"+name] = sum(r[name]*r["initial_amount"] for r in records) if pulse else None
    return data


def daysummary(records):
    out = {"n": len(records)}
    for k in PARTS:
        out[k+"_pct"] = 100*sum(r[k] for r in records)/len(records)
    for k in ("met","opposite","cancellation",*ZONES):
        out[k] = sum(r[k] for r in records) if records[0][k] is not None else None
    return out


def phase(s, day):
    post = s in PULSES and day >= 2
    return dict(day=day, phase="return" if post else "change", elapsed=day-1 if post else day)


def delta(cells, controls, names):
    return {k: (None if cells[0][k] is None else
                Fraction(100,len(cells))*(sum(r[k] for r in cells)-sum(r[k] for r in controls)))
            for k in names}


def verify(plan, stage, cache=None):
    direct, proofs = {}, {}
    for name in dict.fromkeys(("controllers",stage)):
        objects, proofs[name] = receipt(plan,name,cache)
        require(not objects.keys() & direct.keys(), "Repeated sources")
        direct.update(objects)
    base = ROOT/"Analysis"
    prefix = plan+"-"+stage
    meta = json.loads((base/(prefix+".json")).read_bytes())
    verify_inputs(meta, REPORTS)
    require(meta["plan"] == plan and meta["stage"] == stage and meta["measurements"] == proofs,
            "Report with wrong provenance")
    require(meta["arms"] == list(methods(plan,stage)) and meta["pairs"] == [list(pair) for pair in comparisons(plan,stage)],
            "Wrong arms")
    reports = {k: [] for k in ("summary","daily","profiles","effects","contributions")}
    check_files(meta,base,[prefix+"-"+name+".csv" for name in reports])
    def subjects(arm,label):
        code = {"offset-low":9301,"offset-high":9302}.get(label)
        return sorted((i,k) for a,i,k in direct if a == arm and (code is None or k == code))
    def clock(arm,ids,s):
        return [timing(*direct[arm,i,k],s) for i,k in ids]
    def day(arm,ids,s,t):
        return [day_data(*direct[arm,i,k],s,t) for i,k in ids]
    for arm, label, s in product(sorted(methods(plan,stage)), conditions(plan), EVENTS):
        ids = subjects(arm,label)
        profiles = sorted({i for i,_ in ids})
        head = dict(cohort=label, arm=arm, scenario=s)
        stamp = "return" if s in PULSES else "change"
        reports["summary"].append(dict(**head, phase=stamp, profiles=len(profiles),
                                       **frequency(clock(arm,ids,s),s in PULSES)))
        for i in profiles:
            cases = [v for v in ids if v[0] == i]
            reports["profiles"].append(dict(**head, subject=i, phase=stamp,
                                            **frequency(clock(arm,cases,s),s in PULSES)))
        for t in DAYS:
            reports["daily"].append(dict(**head, **phase(s,t), **daysummary(day(arm,ids,s,t))))
    for (arm, control), label, s in product(comparisons(plan,stage),sorted(conditions(plan)),EVENTS):
        ids = subjects(arm,label)
        require(ids == subjects(control,label), "Unpaired comparisons")
        head = dict(cohort=label,arm=arm,control=control,scenario=s,n=len(ids),profiles=len({i for i,_ in ids}))
        reports["effects"].append(dict(**head, phase="return" if s in PULSES else "change",
                                       **delta(clock(arm,ids,s),clock(control,ids,s),COUNTS)))
        for t in DAYS:
            reports["contributions"].append(dict(**head, **phase(s,t),
                **delta(day(arm,ids,s,t), day(control,ids,s,t), DOUBLES)))
    require(meta["rows"] == {k:len(v) for k,v in reports.items()}, "Report counts changed")
    for name, ideal in reports.items():
        compare_rows(load(base/(prefix+"-"+name+".csv")),ideal,name)
    print(plan,stage,len(direct),"history sets,",sum(map(len,reports.values())),
          "independently checked rows,", "raw + archive" if cache else "archive", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--stage", choices=STAGES, default="controllers")
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--cache", type=Path, default=BUILD)
    args = parser.parse_args()
    for current in args.plans:
        verify(current,args.stage,args.cache if args.raw else None)
