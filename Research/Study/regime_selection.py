"""Recreate the TA-10b selection from counted outcomes before allowing trajectory audits."""
from __future__ import annotations

import csv
import json
from itertools import product

from fork_runner import table
from prefix import TZ, sha
from prefix_series import encode
from regime_feedback import ARMS, CELLS, FIELDS, OUTPUT, histories, ranking
from regime_scan import BINARY, HERE, inputs
from regime_select import OUTPUT as TRACKING, SWIFT, prerequisites, selected

ARCHIVE = "b4a4d880fa3aad496382c7d7a471e80a60fb79b7e1cb60d2857aa6a7b1735ea4"


def identity(binary, proof):
    """Audit the published selection even when the exact original Swift executable is unavailable."""
    plan = histories("search")
    values = inputs(binary) if binary else {k: proof[k] for k in ("binary_sha256", "inputs")}
    info = dict(**values, selected=selected().index, group="search", histories=len(plan),
                design_sha256=sha(encode(plan)), tz=TZ)
    if not binary:
        if sha(encode(info)) != ARCHIVE:
            raise ValueError("Unexpected archival study identity")
        for name, digest in values["inputs"].items():
            paths = [root/name for root in (HERE, SWIFT, SWIFT/"Generated", SWIFT/"Control", TRACKING)]
            actual = [p for p in paths if p.is_file()]
            if len(actual) != 1 or sha(actual[0].read_bytes()) != digest:
                raise ValueError(f"{name}: intervention source unavailable or altered")
    return info


def summaries(path):
    with path.open(encoding="utf-8", newline="") as src:
        reader = csv.DictReader(src)
        if tuple(reader.fieldnames) != FIELDS:
            raise ValueError(f"{path}: different outcome schema")
        rows = [{k: v if k in ("arm", "meal", "review") else json.loads(v) for k, v in r.items()} for r in reader]
    if table(rows) != path.read_bytes():
        raise ValueError("Non-canonical or incomplete simulation summaries")
    return rows


def signature(record, directory, names):
    if sorted(record["outputs"]) != sorted(names):
        raise ValueError("Unexpected archive outputs")
    for name in names:
        if record["outputs"][name] != sha((directory/name).read_bytes()):
            raise ValueError(f"Different or incomplete archive {name}")


def provisional(binary=BINARY, folder=OUTPUT):
    prerequisites()
    plan = histories("search")
    proof = json.loads((folder/"search.json").read_bytes())
    signature(proof, folder, ["search.csv", "ranking.csv", "paired.csv", "sources.csv"])
    expected = dict(**identity(binary, proof), trials=len(plan)*len(ARMS)*len(CELLS))
    if any(proof[k] != value for k, value in expected.items()):
        raise ValueError("Incompatible feedback study or build")
    rows = summaries(folder/"search.csv")
    order, paired = ranking(rows)
    with (folder/"sources.csv").open(newline="", encoding="utf-8") as src:
        checksums = list(csv.DictReader(src))
    for (s, n), r in zip(plan, checksums, strict=True):
        if (int(r["subject"]), int(r["seed"])) != (s, n) or len(bytes.fromhex(r["sha256"])) != 32:
            raise ValueError("Missing or repeated source")
    winner = order[0]["index"]
    if (proof["provisional"] != winner or proof["within_bounds"] != sum(r["P_exact"] == "0" for r in order)
            or (folder/"ranking.csv").read_bytes() != table(order)
            or (folder/"paired.csv").read_bytes() != table(paired)):
        raise ValueError("Different intervention ranking")
    chosen = ("control", -1), ("joint", winner)
    selected_rows = [r for r in rows if (r["arm"], r["index"]) in chosen]
    index = {}
    for case in plan:
        index[case] = {}
        for variant in chosen:
            index[case][variant] = []
    for r in selected_rows:
        index[r["subject"], r["seed"]][r["arm"], r["index"]].append(r)
    if any(len(index[case][v]) != len(CELLS) for case, v in product(plan, chosen)):
        raise ValueError("Missing per-condition summaries")
    return order[0], index
