"""TA-18 synthetic daily tapes. Regenerate from TA-13 raw traces or check both clocks offline."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
import io
import json
from pathlib import Path
from time import monotonic

from cadence import audit
from campaign import BUILD
from certainty import EDIT, LEADS, band, clock, pack, prefixes, unpack
from certainty_oracle import read_clock, traceback
from fork_runner import publish, table
from inference import count_at, key
from metrics import DAY, SCENARIOS, START, parse
from paired_evidence import evidence, interventions, proposal
from paired_runner import STAGES, fetch, matrix
from prefix import HEADER, sha
from prefix_controls import signature
from prefix_series import encode
from review_bound import HORIZONS, OUTPUT as TIMING
from schedule_cases import HERE, PLANS

DEST = HERE.parent/"Results/TA18"
MEASUREMENTS = DEST/"Measurements"
SOURCES = ("CERTAINTY.md", "certainty.py", "certainty_oracle.py", "certainty_measure.py",
           "paired_evidence.py", "paired_runner.py", "schedule_cases.py", "review_bound.py",
           "inference.py", "cadence.py", "metrics.py")


def extract(raw, expected):
    if sha(raw) != expected["sha256"] or not raw.startswith(HEADER):
        raise ValueError("This is not the earlier daily recording")
    samples = parse(raw)
    events = audit(samples, "standard")
    data = {}
    for review in events:
        day = review["day"]
        end = START+DAY*day
        data[day] = (review["actual"], tuple(band(r["cgm"]) for r in samples[end-DAY:end]))
    if set(data) != set(range(1, 6)):
        raise ValueError("Five review days required")
    return data


def earlier(plan, stage, planned):
    if stage != "controllers" or plan == "offset":
        return {}, None
    path = TIMING/(plan+"-manifest.json")
    record = json.loads(path.read_bytes())
    original = TIMING/(plan+"-events.csv")
    if signature(original) != record["events_sha256"]:
        raise ValueError("Altered TA-09b record")
    checks = {}
    for row in csv.DictReader(io.StringIO(original.read_text(encoding="utf-8"))):
        case = replace(key(row), policy="standard")
        index = (case, int(row["day"]), row["policy"])
        if index in checks:
            raise ValueError("Repeated TA-09b day")
        checks[index] = row
    if set(checks) != {(c, day, schedule) for c in planned if c.arm in ("combined", "memory")
                       for day in range(1, 6) for schedule in ("bound", "hybrid")}:
        raise ValueError("Not all TA-09b checks were available")
    return checks, signature(path)


def audit_earlier(checks, c, day, locked, reference, instant):
    if checks and c.arm in ("combined", "memory"):
        fields = instant.fields()
        for rule in ("bound", "hybrid"):
            r = checks[c, day, rule]
            if (r["potential"] != reference or int(r["locked"]) != int(locked) or int(r["missed"])
                    or int(r["invited"]) != max(instant.invited(10), int(r["early"]))
                    or any(int(r[f"mask_{m}"]) != (fields[f"mask_{m}"] & EDIT) for m in HORIZONS)):
                raise ValueError("Inconsistent overlap with the original TA-09b closed loops")


def scan(values, locked, actual, earlier_row, day):
    if (values.count(2), values.count(0)+values.count(1), values.count(0)) != tuple(
            count_at(earlier_row[f"d{day}_{name}"], DAY) for name in ("tir", "tbr70", "tbr54")):
        raise ValueError("Mismatched sensor bins")
    states = tuple(prefixes(values, locked))
    reverse = tuple(traceback(values, locked))
    measured = clock(states)
    if (reverse != states[::-1] or read_clock(reverse) != measured
            or measured.action != (actual if actual in ("up", "down") else "keep")):
        raise ValueError("Mismatched permitted actions or earlier clock")
    if measured.invited(0) != int(actual in ("up", "down")):
        raise ValueError("A zero-minute invitation must be an edit")
    return measured


def daily(c, prior, data, checks):
    base = prior[c]
    confirmed = dict(interventions(base))
    result, clocks = [], []
    for day in range(1, 6):
        actual, values = data[day]
        locked = day-1 in confirmed
        proposed = proposal(base, day)
        if actual != confirmed.get(day, "stable" if proposed == "stable" else "blocked"):
            raise ValueError("The daily annotation differs from the earlier study")
        instant = scan(values, locked, actual, base, day)
        audit_earlier(checks, c, day, locked, actual, instant)
        result.append(dict(arm=c.arm, subject=c.subject, seed=c.seed, scenario=c.scenario, day=day,
                           locked=int(locked), event=actual, **instant.fields(),
                           tape=pack(values), sha256=base["sha256"]))
        clocks.append(instant)
    if sum(t.invited(0) for t in clocks) != base["edits"]:
        raise ValueError("Unexpected action count")
    for t, row in zip(clocks, result, strict=True):
        if row["locked"] and (t.action != "keep" or t.certain != DAY*5):
            raise ValueError("A lock must be resolved from the beginning")
        if not row["locked"] and t.action == "keep" and t.certain > 10:
            raise ValueError("Three unseen very low readings must remain possible")
    return result, tuple(clocks)


def existing(path):
    with path.open(newline="", encoding="utf-8") as src:
        entries = list(csv.DictReader(src))
    if len(entries) % 5:
        raise ValueError("Incomplete recorded tape")
    for start in range(0, len(entries), 5):
        dayrows = entries[start:start+5]
        yield {int(r["day"]): (r["event"], unpack(r["tape"])) for r in dayrows}


def measurements(plan, stage, *, cache=None, output=MEASUREMENTS, write=False):
    if write and cache is None:
        raise ValueError("An initial publication requires the raw traces")
    started = monotonic()
    units, prior = matrix(plan, stage)
    worlds, paired_hash = evidence(plan, stage)
    if list(worlds) != units:
        raise ValueError("Earlier clock identities are incomplete")
    planned = [replace(c, scenario=s, policy="standard") for c in units for s in SCENARIOS]
    checks, timing_hash = earlier(plan, stage, planned)
    prefix = f"{plan}-{stage}"
    filename = prefix+"-days.csv"
    sources = {f: signature(HERE/f) for f in SOURCES}
    days = existing(output/filename) if cache is None else (
        extract(fetch(plan, c, cache), prior[c]) for c in planned)
    results, clocks = [], {}
    for i, (c, data) in enumerate(zip(planned, days, strict=True), 1):
        try:
            rows, clocks[c] = daily(c, prior, data, checks)
            results.extend(rows)
        except Exception as exc:
            raise ValueError(f"{c.key}: incomplete or inconsistent day evidence") from exc
        if i % 200 == 0 or i == len(planned):
            print(f"{prefix} {i}/{len(planned)} | {i*5*(DAY+1)} prefixes | {monotonic()-started:.1f}s", flush=True)
    if sources != {f: signature(HERE/f) for f in SOURCES} or matrix(plan, stage) != (units, prior):
        raise ValueError("Evidence changed while measuring")
    payload = table(results)
    record = dict(plan=plan, stage=stage, cases=len(planned), days=len(results), leads=list(LEADS),
                  prefixes=len(results)*(DAY+1), earlier_checks=len(checks), paired_sha256=paired_hash,
                  timing_sha256=timing_hash, inputs=sources, outputs={filename: sha(payload)})
    receipt = encode(record)
    if write:
        output.mkdir(parents=True, exist_ok=True)
    for name, blob in ((filename, payload), (prefix+".json", receipt)):
        if write:
            publish(output, name, blob)
        if (output/name).read_bytes() != blob:
            raise ValueError(f"Different recording at {name}")
    return {c: (prior[c], clocks[c]) for c in planned}, sha(receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--stage", choices=STAGES, default="controllers")
    parser.add_argument("--cache", type=Path, default=BUILD)
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        measurements(plan, args.stage, cache=args.cache if args.raw or args.write else None, write=args.write)


if __name__ == "__main__":
    main()
