"""TA-12: recover the bounds and the retrospective optima from the complete repository evidence."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
from itertools import groupby
import json
from pathlib import Path

from fork_runner import publish, table
from inference import HASH
from metrics import Case
from necessity import Branch, loss_vector, partition
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from regime_freeze import frozen
from regime_selection import signature as verify_outputs
from schedule_bounds import groups, pair
from schedule_cases import (DYNAMIC, HERE, OUTPUT, PLANS, arms, expected_policies, fixed, original, predictions)
from schedule_check import COUNTS, FIVE
from schedule_runner import DEST, approved, identity, input_table

REPORTS = OUTPUT/"Comparisons"


def read(path):
    with path.open(newline="") as src:
        reader = csv.DictReader(src)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"{path}: missing or duplicate headings")
        return list(reader)


def job(row):
    return Case(row["arm"], int(row["subject"]), int(row["seed"]), row["scenario"], "fixed")


def branch(row, stim):
    marks = row["potential"]
    if (row["stimuli"] != stim or not HASH.fullmatch(row["sha256"]) or len(marks) != 5
            or set(marks)-set(FIVE.values()) or FIVE["none"] in marks):
        raise ValueError("Invalid history evidence")
    potential = sum(1 << i for i, x in enumerate(marks) if x in (FIVE["up"], FIVE["down"]))
    x = Branch(int(row["offered"]), int(row["possible"]), int(row["executed"]), tuple(int(row[k]) for k in COUNTS))
    if int(row["plans"]) != len(x.members()) or potential != x.possible:
        raise ValueError("Wrong number of schedules or edit opportunities")
    if x.offered != min(x.members()):
        raise ValueError("Unexpected class representative")
    return x


def verify_cell(plan, c, evidence, link, prior):
    if (job(link) != c or len(evidence) != int(link["classes"]) or not HASH.fullmatch(link["evidence_sha256"])
            or any(job(row) != c for row in evidence)):
        raise ValueError(f"{c.key}: inconsistent case evidence")
    classes = [branch(r, prior[c]["stimuli"]) for r in evidence]
    if [m.offered for m in classes] != sorted(m.offered for m in classes):
        raise ValueError("Unexpected ordering")
    all_masks = partition(classes)
    policies = expected_policies(plan, c.arm)
    for name, mask in (("fixed", 0), ("standard", 31), ("spaced", 10)):
        if name not in policies:
            if link[name]:
                raise ValueError("Unplanned comparison")
            continue
        endpoint = prior[replace(c, policy=name)]
        observed = all_masks[mask]
        if (link[name] != endpoint["sha256"] or observed.loss != loss_vector(endpoint)
                or observed.executed.bit_count() != endpoint["edits"]):
            raise ValueError("Independent endpoint disagreement")
    if evidence[0]["sha256"] != link["fixed"]:
        raise ValueError("Missing complete fixed trajectory")
    return classes


def archive(plan, prior, response, folder=DEST):
    proof = json.loads((folder/(plan+".json")).read_bytes())
    verify_outputs(proof, folder, [plan+".csv", plan+"-links.csv"])
    binary = proof["binary_sha256"]
    if not HASH.fullmatch(binary):
        raise ValueError("Invalid program digest")
    info = identity(binary, response)
    spec = input_table(plan, prior, approved(folder, info))
    rows = read(folder/(plan+".csv"))
    links = read(folder/(plan+"-links.csv"))
    found = {}
    ordered = groupby(rows, key=job)
    for c, (case, members), link in zip(fixed(plan, arms(plan)), ordered, links, strict=True):
        if c != case or case in found:
            raise ValueError("Missing, duplicated or out-of-order task")
        found[case] = verify_cell(plan, c, list(members), link, prior)
    expected = dict(**info, **spec, classes=len(rows), comparisons=sum(2+bool(r["spaced"]) for r in links),
                    outputs=proof["outputs"])
    if proof != expected or sum(int(r["plans"]) for r in rows) != spec["schedules"]:
        raise ValueError("The schedule manifest has changed")
    return found


def calculate(plan, candidates, reference, branches, dynamic):
    cases = fixed(plan, DYNAMIC if dynamic else arms(plan))
    controls = fixed(plan, ("trio",))
    if not dynamic and (set(branches) != set(cases) or len(branches) != len(cases)):
        raise ValueError("Incomplete enumeration")
    if dynamic and (plan != "primary" or branches):
        raise ValueError("Dynamic cases use the separate endpoint comparison")
    detail = []
    for c in cases:
        detail += pair(c, candidates, reference, branches.get(c))
    if not dynamic:
        for c in controls:
            detail += pair(c, reference, reference)
    expected = 6*len(cases) + (0 if dynamic else 3*len(controls))
    if len(detail) != expected or len(controls) % 5:
        raise ValueError("Not every case has the planned outcomes")
    summary = groups(plan, detail, len(controls)//5)
    if sum(r["histories"] for r in summary if r["plan"] == plan) != expected:
        raise ValueError("A case was lost during aggregation")
    return detail, summary


def generate(plan, dynamic, response=None):
    reference = original(plan, dynamic=dynamic)
    if dynamic:
        source, branches = reference, {}
    else:
        source = predictions(plan)
        branches = archive(plan, source, response)
    detail, summary = calculate(plan, source, reference, branches, dynamic)
    name = plan+"-dynamic" if dynamic else plan
    documents = {name+"-cases.csv": table(detail), name+"-groups.csv": table(summary)}
    files = [HERE/name for name in ("NECESSITY.md", "necessity.py", "schedule_bounds.py", "schedule_cases.py",
                                    "schedule_analysis.py", "inference.py", "metrics.py", "campaign.py")]
    if not dynamic:
        files += [DEST/(plan+".json")]
    record = dict(plan=plan, scope="dynamic" if dynamic else "main", comparisons=len(detail), groups=len(summary),
                  inputs={p.name: signature(p) for p in files}, outputs={k: sha(v) for k, v in documents.items()},
                  controls_sha256=sha(encode({c.key: r["sha256"] for c, r in reference.items()})))
    return {**documents, name+".json": encode(record)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--dynamic", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.dynamic and args.plans != ["primary"]:
        parser.error("Use --dynamic only for the primary cohort")
    if args.write:
        REPORTS.mkdir(exist_ok=True, parents=True)
    index = None if args.dynamic else frozen()
    for group in args.plans:
        files = generate(group, args.dynamic, index)
        for key, blob in files.items():
            if args.write:
                publish(REPORTS, key, blob)
            if (REPORTS/key).read_bytes() != blob:
                raise ValueError(f"{key}: different study result")
            print(key, len(blob), sha(blob))
