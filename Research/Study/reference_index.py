"""Offline inventory of the twelve planned Trio reference groups and seven iPhone data families.

No time series are regenerated. Gate calculations read complete groups through the original
analysis scripts only. This tool reports integrity and scope, never efficacy.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
from hashlib import sha256
import io
import json
from pathlib import Path
import sys

from analyze import MEAL_ARMS, RESULTS
from app_data import DESTINATION, FAMILIES, audit, block
from campaign import cases
from fork_runner import publish
from inference import load
from original_replay import DYNAMIC, FOLDERS, matrix
from prefix_series import encode

BASELINE = "3491b2b12894cabc5701f9b036be00e25c685485"
NAME = "ReferenceIndex.json"
GROUPS = tuple((plan, "trio") for plan in FOLDERS)+tuple(("primary", arm) for arm in DYNAMIC)
ARMS = ("adapt", "ablation")


def digest(data):
    return sha256(data).hexdigest()


def published(root, name, planned):
    """Only final or whole consecutive profiles can be counted. Reject ambiguous duplicate sources."""
    target = root/name
    partial = target.with_suffix(".partial.csv")
    if target.exists() and partial.exists():
        raise ValueError(f"{name}: both final and partial tables are present")
    if not target.exists() and not partial.exists():
        return dict(state="pending", table=None, table_sha256=None), {}
    path = target if target.exists() else partial
    if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"{name}: expected a regular table under Results")
    raw = path.read_bytes()
    count = sum(1 for _ in csv.DictReader(io.StringIO(raw.decode("utf-8"), newline="")))
    final = path == target
    if not 0 < count <= len(planned) or final and count != len(planned):
        raise ValueError(f"{name}: incomplete or unexpected row count")
    if not final and count < len(planned) and planned[count-1].subject == planned[count].subject:
        raise ValueError(f"{name}: interrupted profile in partial table")
    selected = planned[:count]
    values = load(path, selected)
    if list(values) != selected or raw != path.read_bytes():
        raise ValueError(f"{name}: wrong row order or file changed during validation")
    return dict(state="complete" if final else "partial",
                table=path.relative_to(root).as_posix(), table_sha256=digest(raw)), values


def predictors(plan, root):
    """The designated comparison arms for the shared stimulus check; not a new experiment."""
    arms = ARMS
    planned = cases(plan, arms)
    name = Path(FOLDERS[plan])/f"{plan}-adapt-ablation.csv"
    if plan == "pilot":
        name = Path("Pilot/selected.csv")
    elif plan == "coordination":
        name = Path("TA07")/(plan+"-"+"-".join(MEAL_ARMS)+".csv")
        arms = MEAL_ARMS
        planned = cases(plan, arms)
    elif plan == "offset":
        from offset_runner import ARMS as OFFSETS, expected
        name = Path("TA11/predictors.csv")
        arms = OFFSETS
        planned = expected()
    path = root/name
    raw = path.read_bytes()
    peers = load(path, planned)
    if path.read_bytes() != raw:
        raise ValueError("Comparison file changed")
    return dict(table=name.as_posix(), table_sha256=digest(raw), arms=list(arms)), peers


def paired(reference, peers, arms):
    for case, values in reference.items():
        for arm in arms:
            other = replace(case, arm=arm)
            if other not in peers or peers[other]["stimuli"] != values["stimuli"]:
                raise ValueError(f"{case.key}/{arm}: unmatched external stimulus")


def projections(plan, reference, folder):
    prefix, _, _ = FAMILIES[plan]
    packs = {}
    seen = set()
    for subject, seed in sorted({(c.subject,c.seed) for c in reference}):
        rows = set(block(plan, subject, seed).values())
        if rows & seen or not rows <= reference.keys():
            raise ValueError(f"{plan}: incomplete or repeated iPhone block")
        name = f"{prefix}-{subject}-{seed}.json"
        path = folder/name
        if not path.is_file() or path.is_symlink():
            raise ValueError(f"Missing regular iPhone data file {name}")
        data = path.read_bytes()
        audit(data, plan, subject, seed, reference)
        packs[name] = dict(readouts=len(rows), sha256=digest(data))
        seen |= rows
    if seen != reference.keys():
        raise ValueError("Incomplete iPhone coverage")
    return packs


def inventory(root=RESULTS, folder=DESTINATION, strict=False):
    summaries, packs, cohort_inputs = [], {}, {}
    for plan, arm in GROUPS:
        name, planned = matrix(plan, arm)
        source, values = published(root, name, planned)
        if strict and source["state"] != "complete":
            raise ValueError(f"{plan}/{arm} has not been published in full")
        if plan not in cohort_inputs:
            cohort_inputs[plan] = predictors(plan,root)
        comparison, peers = cohort_inputs[plan]
        paired(values, peers, comparison["arms"])
        phone = arm == "trio" and plan in FAMILIES
        display = projections(plan,values,folder) if phone else {}
        if packs.keys() & display.keys():
            raise ValueError("An iPhone file is assigned to multiple reference groups")
        packs.update(display)
        summaries.append(dict(plan=plan, arm=arm, planned=len(planned), recorded=len(values),
                              profiles=len({c.subject for c in values}),
                              planned_profiles=len({c.subject for c in planned}),
                              **source, comparison=comparison, phone=phone, packs=sorted(display)))
    if not folder.is_dir() or {p.name for p in folder.iterdir() if p.suffix.lower() == ".json"} != packs.keys():
        raise ValueError("Unexpected or missing iPhone data files")
    totals = dict(complete=sum(r["state"] == "complete" for r in summaries),
                  groups=len(summaries), recorded=sum(r["recorded"] for r in summaries),
                  planned=sum(r["planned"] for r in summaries), packs=len(packs),
                  readouts=sum(r["readouts"] for r in packs.values()),
                  planned_readouts=sum(r["planned"] for r in summaries if r["phone"]))
    return dict(format=1, baseline=BASELINE, totals=totals, groups=summaries, packs=packs)


def seal(status, root, create=False):
    complete = (tuple((r.get("plan"),r.get("arm")) for r in status["groups"]) == GROUPS
                and all(g["state"] == "complete" for g in status["groups"]))
    if create and not complete:
        raise ValueError("Only final results can be sealed")
    data = encode(status)
    if create:
        publish(root,NAME,data)
    target = root/NAME
    if target.exists() and (target.is_symlink() or target.read_bytes() != data):
        raise ValueError("Reference index differs from the verified files")
    return data


def describe(status):
    print(f"{'Plan':<15} {'Variante':<14} {'Stand':<12} {'Verläufe':>10} {'Profile':>9} {'Pakete':>8}")
    for r in status["groups"]:
        cases_text = f"{r['recorded']}/{r['planned']}"
        subjects = f"{r['profiles']}/{r['planned_profiles']}"
        state = {"pending":"ausstehend", "partial":"Teilstand", "complete":"komplett"}[r["state"]]
        files = len(r["packs"]) if r["phone"] else "–"
        print(f"{r['plan']:<15} {r['arm']:<14} {state:<12} {cases_text:>10} {subjects:>9} {files:>8}")
    print("{complete}/{groups} vollständige Gruppen · {recorded}/{planned} Verläufe · "
          "{packs} iPhone-Pakete mit {readouts}/{planned_readouts} Projektionen".format(**status["totals"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Require every reference group to be final")
    parser.add_argument("--seal", action="store_true", help="Write the final inventory once after completion")
    parser.add_argument("--json", action="store_true", help="Send the current validated inventory to standard output")
    args = parser.parse_args()
    status = inventory(strict=args.strict or args.seal)
    data = seal(status,RESULTS,args.seal)
    if args.json:
        sys.stdout.buffer.write(data)
    else:
        describe(status)
