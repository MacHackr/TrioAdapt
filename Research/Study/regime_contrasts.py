"""Paired TA-10c contrasts from complete groups, including the first 24 h following every pulse."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
from fractions import Fraction
import gzip
import json
from pathlib import Path
import math
import re

from analyze import RESULTS, compare, dataset, warnings
from campaign import BUILD, cases
from fork_runner import publish, table
from inference import estimate, exact, grouped, key, load
from metrics import Case, DAY, HOUR, START, parse
from prefix import sha
from prefix_series import encode
from regime_freeze import frozen
from regime_reference import NEW, OUTPUT, PLANS, SUBSETS, identity, ordered, previous, recovery
from regime_selection import signature

DEST = RESULTS / "TA10/Comparisons"
RAW = dict(primary="confirm", stress="confirm", validation="validation",
           transfer="transfer-reference", coordination="coordination-reference")
ZONES = ("tir", "tbr70", "tbr54", "plasma_tir", "plasma_tbr70", "plasma_tbr54")
RECOVERY = dict(zip(ZONES, ("sensorIn", "sensorLow", "sensorVeryLow", "plasmaIn", "plasmaLow", "plasmaVeryLow"),
                    strict=True))


def contrasts(plan, original):
    if original:
        return [(arm, "trio") for arm in NEW]
    pairs = [("regime", "combined"), ("regimeMemory", "regime")]
    if "memory" in ordered(plan):
        pairs.append(("regimeMemory", "memory"))
    return pairs


def check_replays(folder, plan, index, values):
    proof = json.loads((folder/(plan+".json")).read_bytes())
    if not re.fullmatch(r"[a-f0-9]{64}", proof["binary_sha256"]):
        raise ValueError(f"{plan}: malformed executable identity")
    info = identity(plan, proof["binary_sha256"], index)
    planned = cases(plan, ordered(plan))
    names = [plan+".csv", plan+"-verification.csv"]
    if any(c.scenario in SUBSETS for c in planned):
        names.append(plan+"-recovery.csv")
    signature(proof, folder, names)
    errors = []
    with (folder/(plan+"-verification.csv")).open(newline="", encoding="utf-8") as src:
        for c, row in zip(planned, csv.DictReader(src), strict=True):
            if key(row) != c or any(row[k] != values[c][k] for k in ("sha256", "stimuli")):
                raise ValueError(f"{c.key}: different verification evidence")
            if c.arm in NEW:
                error = float(row["error"])
                if not math.isfinite(error) or not 0 <= error <= 1e-9:
                    raise ValueError("Invalid signal replay")
                errors.append(error)
            elif row["error"] != "":
                raise ValueError("Unexpected error for earlier controller")
            if not 0 <= int(row["reductions"]) <= (18 if c.arm in ("regimeMemory", "memory") else 0):
                raise ValueError("Unexpected meal action")
    n = len(cases(plan, ["combined"]))
    expected = dict(**info, histories=n, earlier=len(planned)-2*n, trajectories=len(planned),
                    signal_error=max(errors), outputs=proof["outputs"])
    if proof != expected:
        raise ValueError("Manifest is not a complete simulation with the selected controller")


def check_period(case, row, summary):
    start = START + (DAY if case.scenario.startswith("pulse") else 6*HOUR)
    if row["start"] != start or not (row["plasmaN"] == DAY and 0 < row["sensorN"] <= DAY):
        raise ValueError("Incorrect recovery period")
    for mode in ("sensor", "plasma"):
        n = row[mode+"N"]
        if not (0 <= row[mode+"VeryLow"] <= row[mode+"Low"] <= n and 0 <= row[mode+"In"] <= n-row[mode+"Low"]):
            raise ValueError("Inconsistent recovery counts")
    if row["rescues"] > summary["rescues"] or row["edits"] > summary["edits"] or min(row["rescues"], row["edits"]) < 0:
        raise ValueError("Incompatible event counts")
    if case.scenario.startswith("pulse"):
        for metric in ZONES[:3]:
            if exact(summary, "d2_"+metric) != Fraction(100*row[RECOVERY[metric]], row["sensorN"]):
                raise ValueError("Day after pulse differs from the original daily count")


def periods(plan, values, folder, original, cache, out):
    want = [k for k in cases(plan, ordered(plan)) if k.scenario in SUBSETS]
    result = {}
    if not want:
        return result
    with (folder/(plan+"-recovery.csv")).open(newline="", encoding="utf-8") as src:
        for c, r in zip(want, csv.DictReader(src), strict=True):
            if key(r) != c:
                raise ValueError("Recovery trace mismatch")
            row = {k: int(v) for k, v in r.items() if k not in vars(c)}
            check_period(c, row, values[c])
            result[c] = row
    if original:
        expected = [c for c in cases(plan, ["trio"]) if c.scenario in SUBSETS]
        if cache is None:
            with (out/(plan+"-trio-recovery.csv")).open(newline="", encoding="utf-8") as src:
                for c, row in zip(expected, csv.DictReader(src), strict=True):
                    if key(row) != c or row.pop("sha256") != values[c]["sha256"]:
                        raise ValueError("Different archived original recovery")
                    result[c] = dict(**vars(c), **{k: int(v) for k, v in row.items() if k not in vars(c)})
                    check_period(c, result[c], values[c])
            return result
        for c in expected:
            raw = gzip.decompress((cache/RAW[plan]/"traces"/(c.key+".csv.gz")).read_bytes())
            if sha(raw) != values[c]["sha256"]:
                raise ValueError("Trio recovery not from the archived comparison")
            result[c] = recovery(c, parse(raw))
            check_period(c, result[c], values[c])
    return result


def event_value(row, metric):
    if metric in RECOVERY:
        name = RECOVERY[metric]
        n = row["plasmaN"] if name.startswith("plasma") else row["sensorN"]
        return Fraction(100*row[name], n)
    return int(row[metric])


def losses(pairs, calculate=exact):
    result = {}
    lost = set()
    for zone in ZONES:
        invalid = []
        for i, p in enumerate(pairs):
            a, b = calculate(p.left, zone), calculate(p.right, zone)
            if (a < b if zone.endswith("tir") else a > b):
                invalid.append(i)
        result[zone+"_worse"] = len(invalid)
        lost.update(invalid)
    result["any_worse"] = len(lost)
    result["listed"] = " ".join(pairs[i].label for i in sorted(lost))
    return result


def summarize(plan, source, after, left, right):
    rows, report = compare(plan, source, left, right)
    if report["gate"]:
        measures = {}
        for r in rows:
            measures.setdefault((r["scenario"], r["policy"], r["option"]), {})[r["metric"]] = r
        indicators = warnings(measures)
        if "warnings" in report and report["warnings"] != indicators:
            raise ValueError("Warning definitions have changed")
        report["warnings"] = indicators
    checks = []
    for (scenario, policy, option), pairs in grouped(plan, source, left, right).items():
        fields = dict(plan=plan, left_arm=left, right_arm=right, scenario=scenario, policy=policy,
                      option=option, n_pairs=len(pairs), n_subjects=len({r.subject for r in pairs}))
        for label, subset, measure, observations in (("full", pairs, exact, 0 if policy == "fixed" else 5),
                                                     ("post", [], event_value, 0 if policy == "fixed" else 1)):
            if label == "post":
                if scenario not in SUBSETS:
                    continue
                for p in pairs:
                    c = Case(left, p.subject, p.seed, scenario, policy, option)
                    a, b = after[c], after[replace(c, arm=right)]
                    if a["sensorN"] != b["sensorN"] or a["start"] != b["start"]:
                        raise ValueError("Different pulse recovery observation frame")
                    subset.append(replace(p, left=a, right=b))
                for k in (*ZONES, "edits", "rescues"):
                    scores = estimate(subset, [measure(p.left, k) for p in subset], [measure(p.right, k) for p in subset])
                    rows.append(dict(**fields, metric="post_"+k, **scores))
            events = {side+"_"+key: sum(measure(getattr(p, side), key) for p in subset)
                      for side in ("left", "right") for key in ("edits", "rescues")}
            checks.append(dict(**fields, window=label, scheduled=observations*len(subset),
                               **events, **losses(subset, measure)))
    return rows, report, checks


def generate(plan, index, original=False, folder=OUTPUT, out=DEST, cache=None):
    source = previous(plan)
    source.update(load(folder/(plan+".csv"), cases(plan, NEW)))
    check_replays(folder, plan, index, source)
    for arm in ordered(plan)[1:]:
        grouped(plan, source, arm, "combined")
    if original:
        archived = dataset(plan, "trio", left="combined")
        source.update({c: archived[c] for c in cases(plan, ["trio"])})
    after = periods(plan, source, folder, original, cache, out)
    data = {}
    if original and after:
        raw = [{**after[c], "sha256": source[c]["sha256"]} for c in cases(plan, ["trio"]) if c.scenario in SUBSETS]
        data[plan+"-trio-recovery.csv"] = table(raw)
    for left, right in contrasts(plan, original):
        summary, report, cases_table = summarize(plan, source, after, left, right)
        name = f"{plan}-{left}-vs-{right}"
        data[name+".csv"] = table(summary)
        data[name+".json"] = encode(report)
        data[name+"-losses.csv"] = table(cases_table)
        if report["gate"]:
            tests = report["gate"]["checks"]
            print(name, "point", sum(x["point_pass"] for x in tests), "intervals",
                  sum(x["interval"] == "meets" for x in tests), "warnings", sum(x["warning"] for x in report["warnings"]))
    kind = "trio" if original else "controllers"
    files = [Path(__file__), folder/(plan+".json")]
    identifiers = [dict(**vars(c), digest=source[c]["sha256"]) for c in cases(plan, (*ordered(plan), *(("trio",) if original else ())))]
    manifest = dict(plan=plan, scope=kind, source_sha256=sha(encode(identifiers)),
                    inputs={p.name: sha(p.read_bytes()) for p in files}, outputs={k: sha(data[k]) for k in sorted(data)})
    return {**data, f"{plan}-{kind}.json": encode(manifest)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--trio", action="store_true")
    parser.add_argument("--raw", action="store_true", help="Recompute Trio recovery from original local traces")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    response = frozen()
    if args.write:
        DEST.mkdir(exist_ok=True, parents=True)
    for p in args.plans:
        files = generate(p, response, args.trio, cache=BUILD if args.raw or args.write else None)
        for key_name, payload in files.items():
            if args.write:
                publish(DEST, key_name, payload)
            if (DEST/key_name).read_bytes() != payload:
                raise ValueError(f"{key_name}: differences in reports")
