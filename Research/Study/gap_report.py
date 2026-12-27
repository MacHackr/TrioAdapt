"""TA-08. Validate published counts, reconstruct paired summaries and the 48 declared conditions."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from fractions import Fraction
import gzip
import io
import json
from itertools import product
import math
import operator
from pathlib import Path
import re
from statistics import fmean, median

from campaign import write_summary
from gap_runner import OUTPUT, encode, manifest
from gaps import CELLS, DURATION, PLANS, digest, missing, sources, start_clock
from inference import Pair, estimate
from metrics import DAY, HOUR, SCENARIOS

BINARY = "916dd6356b2696000145eb072324fc517241c0a2d65716a04036051632ab1859"
PRIMARY = (
    ("hit72", ">", operator.gt),
    ("restricted_h", "<", operator.lt),
    ("tir", ">=", operator.ge),
    *((name, "<=", operator.le) for name in ("tbr70", "tbr54", "model_tbr70", "model_tbr54", "rescues"))
)
ZONES = {"tir": "in", "tbr70": "low", "tbr54": "very"}
STRINGS = ("scenario", "policy", "pattern", "mode", "sha256", "drive", "clock_sha256")
DIGEST = re.compile("[0-9a-f]{64}")
FLOATS = ("nadir", "response_h", "return_h", "pre_factor", "last_factor", "final_relative",
          "first_update_h", "last_update_h")
OPTIONAL = ("response_h", "return_h", "false_shift", "hit24", "hit48", "hit72", "hit144",
            "first_update_h", "last_update_h", "first_missing")
FIELDS = {*STRINGS, *FLOATS, *OPTIONAL, "subject", "seed", "missing_low", "missing_very",
          "rescues", "waiting", "edits", "prevented", "reviews", "eligible_hours", "updates", "factor_changes",
          "empty_hours", "expired", "long_resets", "no_update_after", "frozen_after",
          *(group+"_"+k for group in ("sensor", "model", "d2") for k in ("n", *ZONES.values()))}


def validate(row, case, pattern, mode):
    if (set(row) != FIELDS or None in row.values() or
            not all(DIGEST.fullmatch(row[k]) for k in ("sha256", "drive", "clock_sha256"))):
        raise ValueError("Malformed source record")
    r = {}
    for k, v in row.items():
        if k in STRINGS:
            r[k] = v
        elif k in OPTIONAL and not v:
            r[k] = None
        else:
            r[k] = float(v) if k in FLOATS else int(v)
            if not math.isfinite(r[k]) or r[k] < 0:
                raise ValueError(f"{case.key}: invalid {k}")
    if any(r[k] != getattr(case, k) for k in ("subject", "seed", "scenario", "policy")) or (
            r["pattern"], r["mode"]) != (pattern, mode):
        raise ValueError("Design differs from the planned subjects or observations")
    gaps = missing(pattern, case.subject, case.seed, start_clock(case))
    if r["first_missing"] != (min(gaps)-2*DAY if gaps else None):
        raise ValueError("Different interruption time")
    for group, n in (("sensor", DURATION-len(gaps)), ("model", DURATION),
                     ("d2", DAY-sum(3*DAY <= t < 4*DAY for t in gaps))):
        good, low, very = (r[f"{group}_{zone}"] for zone in ZONES.values())
        if not (r[f"{group}_n"] == n and very <= low <= n-good):
            raise ValueError("Incorrect observation or zone counts")
        for field, column in ZONES.items():
            label = ("" if group == "sensor" else group+"_")+field
            r[label] = Fraction(100*r[f"{group}_{column}"], n)
    if not (r["missing_very"] <= min(r["missing_low"], r["model_very"])
            and r["missing_low"] <= min(len(gaps), r["model_low"])):
        raise ValueError("Incorrect number of model lows while missing")
    if (r["updates"] > r["eligible_hours"] or r["no_update_after"] != int(not r["updates"]) or
            r["frozen_after"] != int(not r["factor_changes"]) or r["waiting"] < len(gaps) or
            r["reviews"] != (5 if case.policy == "standard" else 0) or
            r["edits"]+r["prevented"] > r["reviews"] or r["edits"] > 3 or r["rescues"] > DURATION//6):
        raise ValueError("Clock, review or rescue counts inconsistent")
    for name in ("first_update_h", "last_update_h"):
        t = r[name]
        if (t is None) != (r["updates"] == 0) or (t is not None and
               (t*HOUR >= DURATION-(r["first_missing"] or 0) or not math.isclose(t*HOUR, round(t*HOUR)))):
            raise ValueError("Clock observation outside the study window")
    if r["updates"] and r["last_update_h"] < r["first_update_h"]:
        raise ValueError("Reversed clock")
    if not (.65 <= r["last_factor"] <= 1.45 and .65 <= r["pre_factor"] <= 1.45 and
            math.isclose(r["final_relative"], r["last_factor"]/r["pre_factor"], abs_tol=1e-10)):
        raise ValueError("Invalid endpoint factor")
    pulse, stable = case.scenario.startswith("pulse"), case.scenario == "stable"
    horizon = 24 if pulse else 144
    response, recovery = r["response_h"], r["return_h"]
    if (stable and (r["false_shift"] not in (0, 1) or response is not None)) or (not stable and r["false_shift"] is not None):
        raise ValueError("Invalid shift indicator")
    for t, limit in ((response, horizon), (recovery, 120 if pulse else 0)):
        if t is not None and not (6 <= t <= limit and math.isclose(t*HOUR, round(t*HOUR))):
            raise ValueError("Censoring or time grid error")
    for t in (24, 48, 72, 144):
        if r[f"hit{t}"] != (None if stable else int(response is not None and response <= t)):
            raise ValueError("Detection counts disagree")
    r["restricted_h"] = None if stable else Fraction(round((response or horizon)*HOUR), HOUR)
    r["distance"] = abs(r["final_relative"]-1)
    return r


def load(plan, root=OUTPUT, binary_hash=BINARY):
    expected = manifest(plan, binary_hash)
    meta = json.loads((root/f"{plan}-manifest.json").read_bytes())
    raw = gzip.decompress((root/f"{plan}-observations.csv.gz").read_bytes())
    selected = sources(plan)
    if meta != dict(inputs=expected["inputs"], plan=plan, sources=len(selected), trials=len(selected)*len(CELLS),
                    uncompressed_sha256=digest(raw), design_sha256=digest(encode(expected)), tz=expected["tz"]):
        raise ValueError("Measurement archive, signatures or matrix changed")
    groups = defaultdict(list)
    stream = csv.DictReader(io.StringIO(raw.decode("utf8")))
    for case in selected:
        drives, intact, long = set(), set(), defaultdict(set)
        for pattern, mode in CELLS:
            r = validate(next(stream), case, pattern, mode)
            groups[case.policy, case.scenario, pattern, mode].append(r)
            drives.add(r["drive"])
            if pattern == "clean":
                intact.add(r["sha256"])
            if pattern in ("once120", "once240"):
                long[pattern].add(r["sha256"])
        if any(len(x) != 1 for x in (drives, intact, *long.values())):
            raise ValueError("Input or control output mismatch")
    if next(stream, None) is not None:
        raise ValueError("Additional observations")
    return groups


def summary(plan, key, rows):
    policy, scenario, pattern, mode = key
    pulse, stable = scenario.startswith("pulse"), scenario == "stable"
    def total(k):
        return sum(r[k] for r in rows)
    def mean(k, selected):
        return fmean(r[k] for r in selected) if selected else None
    detected = [r for r in rows if r["response_h"] is not None]
    returned = [r for r in rows if r["return_h"] is not None]
    both = [r for r in detected if r["return_h"] is not None]
    times = [r["first_update_h"] for r in rows if r["first_update_h"] is not None]
    return dict(plan=plan, policy=policy, scenario=scenario, pattern=pattern, mode=mode,
                n=len(rows), profiles=len({r["subject"] for r in rows}), coverage=100*total("sensor_n")/(len(rows)*DURATION),
                **{name: mean(name, rows) for prefix in ("", "model_", "d2_")
                   for name in (prefix+k for k in ZONES)},
                **{k: total(k) for k in ("missing_low", "missing_very", "rescues", "edits", "prevented", "reviews",
                                         "no_update_after", "frozen_after", "expired", "long_resets")},
                **{k: mean(k, rows) for k in ("factor_changes", "updates", "eligible_hours", "empty_hours",
                                             "waiting", "distance", "final_relative")},
                first_update_median_h=median(times) if times else None,
                false_shifts=total("false_shift") if stable else None,
                detected=None if stable else len(detected), hit72=None if stable else total("hit72"),
                restricted_h=None if stable else mean("restricted_h", rows),
                median_observed_h=median(r["response_h"] for r in detected) if detected else None,
                returned_all=len(returned) if pulse else None, returned_among_hits=len(both) if pulse else None,
                return_all_h=mean("return_h", returned), return_hits_h=mean("return_h", both),
                terminal_outside=sum(r["distance"] > .10+1e-12 for r in rows),
                terminal_wrong_sign=(sum((r["final_relative"]-1)*(1 if scenario == "up" else -1) <= 0
                                         for r in rows) if scenario in ("up", "down") else None),
                nadir=min(r["nadir"] for r in rows))


def compare(plan, groups):
    for scenario in ("up", "down"):
        left = groups["fixed", scenario, "pair", "partial"]
        right = groups["fixed", scenario, "pair", "restart"]
        pairs = []
        for a, b in zip(left, right, strict=True):
            if any(a[k] != b[k] for k in ("subject", "seed", "drive", "sensor_n", "pre_factor")):
                raise ValueError("Unpaired source in primary comparison")
            pairs.append(Pair(a["subject"], a["seed"], a, b))
        if len({p.subject for p in pairs}) != 8:
            raise ValueError("Expected eight profile clusters")
        for field, rule, check in PRIMARY:
            stats = estimate(pairs, [r[field] for r in left], [r[field] for r in right])
            lower, upper = sorted((check(stats["lo"], 0), check(stats["hi"], 0)))
            certainty = "meets" if lower else "uncertain" if upper else "contradicts"
            yield dict(plan=plan, policy="fixed", pattern="pair", scenario=scenario,
                       left_arm="partial", right_arm="restart", n=len(left), metric=field, rule=rule,
                       point_pass=check(stats["difference"], 0), interval=certainty, **stats)


def report(plan, root, binary_hash, output):
    groups = load(plan, root, binary_hash)
    policies = ("fixed", "standard") if plan == "validation" else ("fixed",)
    keys = [(p, s, pattern, mode) for p, s, (pattern, mode) in product(policies, SCENARIOS, CELLS)]
    if set(groups) != set(keys):
        raise ValueError("Unexpected group composition")
    records = [summary(plan, key, groups[key]) for key in keys]
    main = list(compare(plan, groups))
    if len(main) != 16:
        raise ValueError("Missing or repeated condition")
    output.mkdir(parents=True, exist_ok=True)
    write_summary(output/f"{plan}-summary.csv", records)
    write_summary(output/f"{plan}-gate.csv", main)
    print(plan, sum(map(len, groups.values())), "histories",
          sum(r["point_pass"] for r in main), "/ 16 point conditions",
          sum(r["interval"] == "meets" for r in main), "/ 16 intervals")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=OUTPUT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--plans", nargs="+", choices=PLANS, default=PLANS)
    parser.add_argument("--binary", type=Path)
    args = parser.parse_args()
    if args.binary and (args.root.resolve() == OUTPUT.resolve() or args.output.resolve() == OUTPUT.resolve()):
        parser.error("Use a separate measurement and analysis folder for a rebuild")
    key = BINARY if not args.binary else digest(args.binary.read_bytes())
    for name in args.plans:
        report(name, args.root, key, args.output)


if __name__ == "__main__":
    main()
