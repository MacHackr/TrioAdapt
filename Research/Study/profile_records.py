"""TA-19: independent input selection and reconstruction of six-day counts from public CSVs."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import math
from pathlib import Path
import re

import numpy as np

from profile_space import ENDPOINTS

HERE = Path(__file__).parent
RESULTS = HERE.parent/"Results"
GROUPS = {
    "primary": ("TA01", 3, (4101, 4102, 4103, 4104)),
    "transfer": ("TA03", 101, (8101, 8102)),
    "validation": ("TA04", 201, (9101,)),
    "coordination": ("TA07", 301, (9201,)),
}
SCENARIOS = ("up", "down", "pulseUp", "pulseDown", "stable")
STAGES = ("controllers", "trio", "dynamic")
DYNAMIC = ("logarithmic", "sigmoid")
MEALS = ("combined", "constant", "current", "memory")
FILTERS = ("regime", "regimeMemory")
ZONES = ("tir", "tbr70", "tbr54")
HASH = re.compile("[0-9a-f]{64}")
DAY = 288
N = 6*DAY


def digest(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path} is not a regular study file")
    return sha256(path.read_bytes()).hexdigest()


def conditions(plan, stage):
    if plan not in GROUPS or stage not in STAGES or (stage == "dynamic" and plan != "primary"):
        raise ValueError(f"No {plan} group for {stage}")
    location, first, seeds = GROUPS[plan]
    return location, tuple(range(first, first+8)), seeds


def contrasts(plan, stage):
    conditions(plan, stage)
    regular = [] if plan == "coordination" else ["adapt"]
    if stage == "trio":
        return [(arm, "trio") for arm in [*regular, "combined", "memory", *FILTERS]]
    if stage == "dynamic":
        return [("adapt", arm) for arm in DYNAMIC]
    initial = [("adapt", "ablation"), ("combined", "adapt")] if regular else []
    return initial + [("memory", "combined"), ("regime", "combined"), ("regimeMemory", "memory")]


def sources(plan, stage):
    folder, _, _ = conditions(plan, stage)
    paths = {}
    if plan != "coordination":
        paths[f"{folder}/{plan}-adapt-ablation.csv"] = ("adapt", "ablation")
    if stage == "dynamic":
        paths.update({f"TA02/primary-{arm}.csv": (arm,) for arm in DYNAMIC})
    else:
        paths[f"TA07/{plan}-combined-constant-current-memory.csv"] = MEALS
        paths[f"TA10/Reference/{plan}.csv"] = FILTERS
        if plan != "coordination":
            paths[f"TA04/{plan}-reversible-calibrated-combined.csv"] = ("reversible", "calibrated", "combined")
        if stage == "trio":
            paths[f"{folder}/{plan}-trio.csv"] = ("trio",)
    return paths


def result_path(plan, arm, against):
    folder = "TA10/Comparisons" if arm in FILTERS else "Analysis"
    prefix = plan if arm == "adapt" else f"{plan}-{arm}"
    return f"{folder}/{prefix}-vs-{against}"


def integer(raw):
    x = float(raw)
    if not math.isfinite(x) or x < 0 or int(x) != x:
        raise ValueError("Nonnegative integer count required")
    return int(x)


def ticks(raw, size):
    x = float(raw)
    if not math.isfinite(x) or not 0 <= x <= 100:
        raise ValueError("Invalid time fraction")
    count = round(size*x/100)
    if abs(x-100*count/size) > 1e-10:
        raise ValueError("Not a possible five-minute count")
    return count


def zone(row, prefix, size):
    inside, low, very = (ticks(row[prefix+k], size) for k in ZONES)
    if low+inside > size or very > low:
        raise ValueError("Non-nested low zones or overlapping targets")
    return inside, low, very


@dataclass(frozen=True)
class Record:
    sha: str
    input_sha: str
    counts: tuple[int, ...]
    edits: int

    def value(self, measure):
        return self.edits if measure == "edits" else self.counts[ZONES.index(measure)]


def validate(row):
    if (row["option"] != "nominal" or not HASH.fullmatch(row["sha256"]) or not HASH.fullmatch(row["stimuli"])
            or float(row["coverage"]) != 100 or float(row["plasma_coverage"]) != 100):
        raise ValueError("An identified complete nominal history is required")
    counts = zone(row, "", N)
    each = [zone(row, f"d{i}_", DAY) for i in range(1, 7)]
    if tuple(map(sum, zip(*each, strict=True))) != counts:
        raise ValueError("Daily and six-day zone counts disagree")
    edits = integer(row["edits"])
    up, down, locked, steady, limit, missing = (
        integer(row["reviews_"+k]) for k in ("up", "down", "blocked", "stable", "limit", "inadequate"))
    if (edits > 3 or limit or missing or edits != up+down or locked > edits
            or edits+locked+steady != {"fixed": 0, "standard": 5}[row["policy"]]):
        raise ValueError("Inconsistent daily observer")
    return Record(row["sha256"], row["stimuli"], counts, edits)


def read(path, arms, ids, seeds):
    expected = set(product(arms, ids, seeds, SCENARIOS, ("fixed", "standard")))
    rows = {}
    with path.open(newline="", encoding="utf-8") as src:
        reader = csv.DictReader(src)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError(f"{path} has incomplete or duplicate headers")
        for r in reader:
            case = (r["arm"], int(r["subject"]), int(r["seed"]), r["scenario"], r["policy"])
            if case in rows or case not in expected or None in r or None in r.values():
                raise ValueError(f"{path}: duplicate, truncated or unexpected {case}")
            rows[case] = validate(r)
    if set(rows) != expected:
        raise ValueError(f"{path}: a partial collection cannot enter the analysis")
    return rows


def load(plan, stage, root=RESULTS):
    _, ids, seeds = conditions(plan, stage)
    records, hashes, tape = {}, {}, {}
    for path, arms in sources(plan, stage).items():
        hashes[path] = digest(root/path)
        for k, row in read(root/path, arms, ids, seeds).items():
            if records.setdefault(k, row) != row:
                raise ValueError(f"Different shared run in {path} at {k}")
            if tape.setdefault(k[1:4], row.input_sha) != row.input_sha:
                raise ValueError(f"Input mismatch in {path} at {k}")
    return records, hashes


def counts(table, arm, ids, seeds):
    """Integer numerator per profile. No resampling of the individual seeds."""
    return np.array([[sum(table[arm, person, seed, s, p].value(metric) for seed in seeds)
                      for s, p, metric in ENDPOINTS] for person in ids], dtype=np.int64)
