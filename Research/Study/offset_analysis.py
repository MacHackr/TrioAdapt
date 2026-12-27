"""Reconstruct every TA-11 comparison from the published archive without a study executable."""
from __future__ import annotations

import argparse
import csv
import json
from math import isfinite, isclose
from pathlib import Path
import re

from campaign import ROOT, cases
from fork_runner import publish, table
from inference import HASH, ID, key, load
from metrics import DAY, LENGTH
from offset_check import ARMS, grid, unrounded
from offset_original import NAME, SPOTS, blocks, required_controls
from offset_outcomes import procedures, profile_counts, summarize_errors, within_profiles
from offset_runner import OUTPUT, aligned, expected, inputs
from prefix import TZ, WIDTH, sha
from prefix_controls import signature
from prefix_series import encode
from regime_contrasts import check_period
from regime_freeze import frozen
from regime_reference import SUBSETS
from regime_selection import signature as verify_outputs

HERE = Path(__file__).parent
DEST = OUTPUT/"Comparisons"


def read(path):
    with path.open(newline="") as src:
        reader = csv.DictReader(src)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"{path}: missing or duplicate headings")
        return list(reader)


def periods(path, planned, values):
    after = {}
    required = [c for c in planned if c.scenario in SUBSETS]
    for c, raw in zip(required, read(path), strict=True):
        if key(raw) != c:
            raise ValueError(f"{c.key}: missing or misordered window")
        row = {k: int(v) for k, v in raw.items() if k not in ID}
        check_period(c, row, values[c])
        if row["sensorN"] != DAY:
            raise ValueError("Unplanned gap in the 24-hour recovery period")
        after[c] = row
    return after


def verify_row(c, row, source, steady):
    if (key(row) != c or any(row[k] != source[k] for k in ("sha256", "stimuli"))
            or any(not HASH.fullmatch(row[k]) for k in ("initial", "review_prefix"))):
        raise ValueError(f"{c.key}: mismatched predictor evidence")
    if (not isclose(float(row["steady"]), steady, abs_tol=1e-12, rel_tol=1e-12)
            or float(row["starting"]) != grid(steady, c.seed)[10]["hourly"]):
        raise ValueError(f"{c.key}: unexpected starting profile")
    if not 0 <= int(row["reductions"]) <= (18 if c.arm in ("regimeMemory", "regimeMemoryZero", "memory") else 0):
        raise ValueError("Unexpected meal intervention")
    if c.arm in ARMS[4:]:
        error = float(row["error"])
        if not isfinite(error) or not 0 <= error <= 1e-9:
            raise ValueError("Filter replay differs")
        return error
    if row["error"] != "":
        raise ValueError("Unexpected filter verification")
    return None


def predictor_archive(folder, response):
    manifest = json.loads((folder/"predictors.json").read_bytes())
    verify_outputs(manifest, folder, ["predictors.csv", "recovery.csv", "checks.csv", "estimates.csv"])
    binary = manifest["binary_sha256"]
    if not HASH.fullmatch(binary):
        raise ValueError("Invalid predictor build identity")
    planned = expected()
    source = load(folder/"predictors.csv", planned)
    after = periods(folder/"recovery.csv", planned, source)
    errors, checks = [], {}
    profiles = {c.subject: unrounded(c.subject) for c in planned if c.seed == 9301 and c.arm == "adapt"
                and c.policy == "fixed" and c.scenario == "stable"}
    for c, r in zip(planned, read(folder/"checks.csv"), strict=True):
        error = verify_row(c, r, source[c], profiles[c.subject])
        if error is not None:
            errors.append(error)
        checks[c] = r
    aligned(checks)
    definition = dict(**inputs(binary, response), histories=120, trajectories=960, estimates=1728,
                      max_error=max(errors), outputs=manifest["outputs"])
    if manifest != definition or len(errors) != 480:
        raise ValueError("Predictor archive disagrees with locked study design")
    return source, after, binary


def verify_reference(report, receipt, values, binary):
    required_controls(receipt["controls"])
    if (receipt["binary_sha256"] != binary or report["binary_sha256"] != binary
            or receipt["original_sources"] != 73 or receipt["tz"] != TZ
            or not re.fullmatch(r"[a-f0-9]{40}", report["revision"])
            or report["revision"] != receipt["revision"]):
        raise ValueError("Wrong executable, revision or original control")
    used, skipped = 0, 0
    for group, proof in zip(blocks(), report["batches"], strict=True):
        trials = [values[c]["sha256"] for c in group]
        widths = proof["steps_by_width"]
        n = sum((i+1)*v for i, v in enumerate(widths))
        if (len(widths) != WIDTH or any(type(k) is not int or k < 0 for k in widths)
                or sum(widths) != LENGTH or n != proof["calls"] or n+proof["saved"] != WIDTH*LENGTH
                or (proof["arm"], proof["subject"], proof["seed"]) != ("trio", group[0].subject, group[0].seed)
                or proof["traces"] != trials or not HASH.fullmatch(proof["evidence_sha256"])):
            raise ValueError("Reference history or observed traces changed")
        used += n
        skipped += proof["saved"]
    if (used, skipped, used+skipped) != (report["calls"], report["saved"], report["total"]):
        raise ValueError("Unexpected number of original decisions")
    for c, spot in zip(SPOTS, report["followup"], strict=True):
        if spot["case"] != c.key or spot["sha256"] != values[c]["sha256"] or spot["bytes_compared"] <= LENGTH:
            raise ValueError("Mismatch in additional direct control")


def reference_archive(folder, binary):
    receipt = json.loads((folder/"prefix-controls.json").read_bytes())
    report = json.loads((folder/(NAME+"-history.json")).read_bytes())
    names = {"controls_sha256": folder/"prefix-controls.json", "measurements_sha256": folder/(NAME+".csv"),
             "recovery_sha256": folder/(NAME+"-recovery.csv"), "series_sha256": HERE/"offset_original.py"}
    if any(signature(path) != report[k] for k, path in names.items()):
        raise ValueError("Original TA-11 result differs from the reference receipt")
    if any(signature(ROOT/path) != digest for path, digest in receipt["inputs"].items()):
        raise ValueError("Different original series sources")
    plan = cases("offset", ["trio"])
    values = load(names["measurements_sha256"], plan)
    verify_reference(report, receipt, values, binary)
    return values, periods(names["recovery_sha256"], plan, values)


def generate(original, folder=OUTPUT):
    source, after, binary = predictor_archive(folder, frozen())
    files = [folder/"predictors.json"]
    tables = {}
    if original:
        values, post = reference_archive(folder, binary)
        source.update(values)
        after.update(post)
        files.append(folder/(NAME+"-history.json"))
    else:
        profiles, errors = summarize_errors(read(folder/"estimates.csv"))
        tables.update({"profiles.csv": table(profiles), "errors.csv": table(errors)})
    reports, stats, losses, exhaustive, decision = procedures(source, after, original)
    name = "trio" if original else "controllers"
    tables.update({name+"-details.json": encode(reports), name+"-effects.csv": table(stats),
                   name+"-losses.csv": table(losses), name+"-enumeration.csv": table(exhaustive),
                   name+"-summary.csv": table(decision), name+"-events.csv": table(profile_counts(source, original)),
                   name+"-condition.csv": table(within_profiles(source, after, original))})
    files.extend(HERE/p for p in ("offset_analysis.py", "offset_outcomes.py", "offset_exact.py", "regime_contrasts.py",
                                   "analyze.py", "inference.py"))
    receipt = dict(stage=name, comparisons=len(decision), binary_sha256=binary,
                   inputs={p.name: signature(p) for p in files}, outputs={k: sha(v) for k, v in tables.items()})
    return {**tables, name+".json": encode(receipt)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trio", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    outputs = generate(args.trio)
    if args.write:
        DEST.mkdir(exist_ok=True, parents=True)
    for label, blob in outputs.items():
        if args.write:
            publish(DEST, label, blob)
        if (DEST/label).read_bytes() != blob:
            raise ValueError(f"{label}: different TA-11 comparison")
        if label.endswith("-summary.csv"):
            print(blob.decode(), end="")
