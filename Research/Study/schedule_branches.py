"""TA-12 supplemental audit. Deliberately sample distinct edit histories, never favorable glucose outcomes."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
from time import monotonic

from fork_runner import publish
from inference import HASH
from necessity import MASKS, partition
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from regime_freeze import frozen
from schedule_analysis import archive, job, read
from schedule_cases import HERE, PLANS, arms, direct_cases, predictions
from schedule_check import compare_direct
from schedule_runner import BINARY, DEST, WORK, fetch, identity

NAME = "branches.json"
SUBDIR = "branches"


def rank(c, group):
    return -len(group), -max(r.executed.bit_count() for r in group), c.subject, c.seed, c.scenario


def select(plan, groups):
    excluded = {c for cohort, c in direct_cases() if cohort == plan}
    chosen = []
    for arm in arms(plan):
        eligible = [c for c in groups if c.arm == arm and c not in excluded]
        if not eligible:
            raise ValueError(f"{plan}/{arm} has no disjoint extra control")
        chosen.append(min(eligible, key=lambda c: rank(c, groups[c])))
    return chosen


def details(plan, case, group, rows, link):
    by_mask = partition(group)
    leaders = [r.offered for r in group]
    if (job(link) != case or int(link["classes"]) != len(group) or len(rows) != len(group)
            or any(job(r) != case for r in rows) or [int(r["offered"]) for r in rows] != leaders):
        raise ValueError("Selected classes and row identities disagree")
    return dict(plan=plan, case=asdict(case), classes=len(group), leaders=leaders,
                representatives=[r["sha256"] for r in rows], proof=link["evidence_sha256"],
                assigned=[by_mask[m].offered for m in MASKS], changes=[by_mask[m].executed for m in MASKS])


def evidence(folder, index):
    items, sources = [], {}
    for plan in PLANS:
        groups = archive(plan, predictions(plan), index, folder)
        selected = select(plan, groups)
        rows = {c: [] for c in selected}
        for entry in read(folder/(plan+".csv")):
            c = job(entry)
            if c in rows:
                rows[c].append(entry)
        links = {job(entry): entry for entry in read(folder/(plan+"-links.csv"))}
        for c in selected:
            items.append((c, details(plan, c, groups[c], rows[c], links[c])))
        sources[plan] = signature(folder/(plan+".json"))
    if len(items) != 28 or len(set(c for c, _ in items)) != 28:
        raise ValueError("Incomplete or overlapping supplemental design")
    receipt = json.loads((folder/"controls.json").read_bytes())
    origin = identity(receipt["binary_sha256"], index)
    return items, dict(**origin, membership=sources, controls_sha256=signature(folder/"controls.json"),
                       audit_sha256=signature(Path(__file__)), plan_sha256=signature(HERE/"NECESSITY_AUDIT.md"),
                       interpretation_sha256=signature(HERE/"schedule_analysis.py"))


def check(row, d):
    if (row.keys() != set(d) | {"sources", "direct_sha256", "exact_bytes"}
            or any(row[k] != d[k] for k in d)
            or type(row["exact_bytes"]) is not int or row["exact_bytes"] <= 0):
        raise ValueError("Changed case, membership or byte count")
    receipt = row["sources"]
    if (len(receipt) != len(MASKS) or not HASH.fullmatch(row["direct_sha256"])
            or any(not HASH.fullmatch(x) for x in receipt)):
        raise ValueError("Missing or invalid direct trajectory receipts")
    if [receipt[m] for m in d["leaders"]] != d["representatives"]:
        raise ValueError("At least one representative differs from the original schedule archive")


def verify(rows, items, info):
    for row, (_, detail) in zip(rows, items, strict=True):
        check(row, detail)
    split = sum(d["classes"] > 1 for _, d in items)
    if not split:
        raise ValueError("None of the supplemental cases exercise branching")
    return dict(**info, histories=len(MASKS)*len(items), exact_bytes=sum(r["exact_bytes"] for r in rows),
                branching=split, single=len(items)-split, maximum=max(d["classes"] for _, d in items), probes=rows)


def run(items, info, binary, cache, cache_only):
    if (signature(binary) != info["binary_sha256"] or
            (cache/"identity.json").read_bytes() != encode(identity(signature(binary), info["response"]))):
        raise ValueError("Archive or direct binary does not match the previous release")
    extra = cache/SUBDIR
    if not cache_only:
        extra.mkdir(exist_ok=True)
        if not (extra/"sources.json").exists() and any(extra.iterdir()):
            raise ValueError("Unidentified direct cache")
        publish(extra, "sources.json", encode(info))
    if (extra/"sources.json").read_bytes() != encode(info):
        raise ValueError("Incompatible extra cache")
    rows = []
    start = monotonic()
    for i, (c, data) in enumerate(items, 1):
        packed, evidence_sha, _ = fetch(binary, cache, c, info["response"], False, True)
        if (evidence_sha != data["proof"] or [sha(x.raw) for x in packed] != data["representatives"]
                or [x.branch.offered for x in packed] != data["leaders"]):
            raise ValueError(f"{c.key}: original class evidence changed")
        direct, proof, hit = fetch(binary, extra, c, info["response"], True, cache_only)
        size = compare_direct(packed, direct)
        if [r.branch.executed for r in direct] != data["changes"]:
            raise ValueError("Direct edits and archived edits disagree")
        row = dict(**data, sources=[sha(x.raw) for x in direct], direct_sha256=proof, exact_bytes=size)
        check(row, data)
        rows.append(row)
        print(f"{i}/{len(items)} | {monotonic()-start:.1f}s | {c.key} | {len(packed)} classes",
              "cache" if hit else "computed", flush=True)
    if signature(binary) != info["binary_sha256"]:
        raise ValueError("Program changed during audit")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    raw = parser.add_mutually_exclusive_group()
    raw.add_argument("--write", action="store_true", help="Run all direct checks and seal the supplemental receipt")
    raw.add_argument("--cache-only", action="store_true", help="Compare the raw bytes again, no computation or writes")
    parser.add_argument("--binary", type=Path, default=BINARY)
    parser.add_argument("--cache", type=Path, default=WORK)
    parser.add_argument("--folder", type=Path, default=DEST)
    args = parser.parse_args()
    source = args.folder/NAME
    index = frozen()
    items, info = evidence(args.folder, index)
    if args.write or args.cache_only:
        rows = run(items, info, args.binary, args.cache, args.cache_only)
        if (items, info) != evidence(args.folder, index):
            raise ValueError("Changed study inputs during supplemental audit")
    else:
        rows = json.loads(source.read_bytes())["probes"]
    report = verify(rows, items, info)
    if args.write:
        publish(args.folder, NAME, encode(report))
    if source.read_bytes() != encode(report):
        raise ValueError("Different supplemental results")
    print(report["histories"], "direct histories,", report["branching"], "branching cases and", report["single"],
          "single-class cases. Checked", "raw bytes" if args.write or args.cache_only else "published evidence")


if __name__ == "__main__":
    main()
