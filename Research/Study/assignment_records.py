"""TA-26. Integer summaries of whole feedback trajectories, never individual actions."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
import json
from math import isclose

import numpy as np

from profile_records import (DAY, N, RESULTS, SCENARIOS, ZONES, conditions, digest, integer, result_path,
                             sources, validate, zone)

PLANS = ("primary", "transfer")
ARMS = ("trio", "adapt", "combined", "memory", "regime", "regimeMemory", "pool", "onlineBand")
EXTRA = {"pool": "TA21", "onlineBand": "TA22"}
PLAIN = ("fixed", "standard")
PERMANENT = ("up", "down")
TEMPORARY = ("pulseUp", "pulseDown")
# All entries are penalties relative to Trio. Positive is worse. Convert back for publication.
SENSOR = tuple(product(PERMANENT, PLAIN, ZONES))
MODEL = tuple(product(PERMANENT, PLAIN, ("plasma_"+z for z in ZONES)))
RESCUES = tuple(product(PERMANENT, PLAIN, ("rescues",)))
EDITS = tuple(product(PERMANENT, ("standard",), ("edits",)))
STABLE = (("stable", "standard", "edits"),)
RETURN = tuple(product(TEMPORARY, PLAIN, ("d2_"+z for z in ZONES)))
PULSE_EDITS = tuple(product(TEMPORARY, ("standard",), ("edits",)))
FIELDS = SENSOR + MODEL + RESCUES + EDITS + STABLE + RETURN + PULSE_EDITS
ORIENTATION = np.array([-1 if field.endswith("tir") else 1 for _, _, field in FIELDS], dtype=np.int64)


@dataclass(frozen=True)
class Sample:
    tape: str
    run: str
    cgm: tuple
    model: tuple
    second: tuple
    edits: int
    rescues: int

    def value(self, field):
        if field in ("edits", "rescues"):
            return getattr(self, field)
        prefix, _, zone_name = field.rpartition("_")
        return {"": self.cgm, "plasma": self.model, "d2": self.second}[prefix][ZONES.index(zone_name)]


def sample(row):
    summary = validate(row)
    number = integer(row["rescues"])
    if number > N:
        raise ValueError("Too many rescue events")
    return Sample(summary.input_sha, summary.sha, summary.counts, zone(row, "plasma_", N), zone(row, "d2_", DAY),
                  summary.edits, number)


def groups(plan):
    if plan not in PLANS:
        raise ValueError("Expected a complete eight-profile group with repeated starts")
    _, ids, seeds = conditions(plan, "trio")
    return ids, seeds


def archives(plan):
    groups(plan)
    return {**sources(plan, "trio"),
            f"TA21/{plan}-measurements.csv": ("adapt", "equal", "pool"),
            f"TA22/{plan}-measurements.csv": ("adapt", "staticBand", "onlineBand")}


def panel(plan, root=RESULTS):
    ids, seeds = groups(plan)
    observations, inputs, tapes = {}, {}, {}
    for path, arms in archives(plan).items():
        inputs[path] = digest(root/path)
        remaining = set(product(arms, ids, seeds, SCENARIOS, PLAIN))
        with (root/path).open(encoding="utf-8", newline="") as src:
            rows = csv.DictReader(src)
            if not rows.fieldnames or len(set(rows.fieldnames)) != len(rows.fieldnames):
                raise ValueError(f"{path}: missing or duplicate header")
            for row in rows:
                if None in row or None in row.values():
                    raise ValueError(f"{path}: wrong column count")
                key = (row["arm"], int(row["subject"]), int(row["seed"]), row["scenario"], row["policy"])
                if key not in remaining:
                    raise ValueError(f"{path}: duplicate or unplanned {key}")
                remaining.remove(key)
                value = sample(row)
                if tapes.setdefault(key[1:4],value.tape) != value.tape:
                    raise ValueError(f"{path}: unpaired stimuli for {key}")
                if observations.setdefault(key,value) != value:
                    raise ValueError(f"{path}: inconsistent repeat for {key}")
        if remaining:
            raise ValueError(f"{path}: incomplete set of histories")
    result = np.array([[[[observations[arm,person,seed,scenario,policy].value(measure)
                          for scenario,policy,measure in FIELDS] for arm in ARMS] for seed in seeds]
                       for person in ids], dtype=np.int64)
    penalty = (result - result[:,:,:1,:])*ORIENTATION
    return penalty, inputs


def report_name(plan, arm):
    if arm in EXTRA:
        return f"{EXTRA[arm]}/Analysis/{plan}-{arm}-vs-trio"
    return result_path(plan,arm,"trio")


def scale(field, pairs):
    if field in ("edits","rescues"):
        return Fraction(1, pairs)
    return Fraction(100, pairs*(DAY if field.startswith("d2_") else N))


def check_homogeneous(plan, penalty, inputs, root=RESULTS):
    ids, seeds = groups(plan)
    if penalty.shape != (len(ids),len(seeds),len(ARMS),len(FIELDS)) or np.any(penalty[:,:,0,:]):
        raise ValueError("Wrong set of profiles or reference")
    n = len(ids)*len(seeds)
    totals = penalty.sum(axis=(0,1))*ORIENTATION
    proof = {}
    for j, arm in enumerate(ARMS[1:], start=1):
        stem = report_name(plan,arm)
        for suffix in (".csv",".json"):
            name = stem+suffix
            inputs[name] = digest(root/name)
        summary = json.loads((root/(stem+".json")).read_bytes())
        if (summary["plan"],summary["left"],summary["right"]) != (plan,arm,"trio"):
            raise ValueError(f"{stem}: wrong reference")
        missing = set(SENSOR + EDITS)
        passed = 0
        for item in summary["gate"]["checks"]:
            key = (item["scenario"],item["policy"],item["metric"])
            if key not in missing:
                raise ValueError(f"{stem}: incorrect or repeated endpoint {key}")
            missing.remove(key)
            i = FIELDS.index(key)
            numerator = int(totals[j,i])
            meets = (numerator < 0 if key in EDITS else numerator*int(ORIENTATION[i]) <= 0)
            if item["point_pass"] is not meets or not isclose(
                    float(scale(key[2],n)*numerator), item["difference"], abs_tol=1e-10, rel_tol=0):
                raise ValueError(f"{stem}: differing original effect {key}")
            passed += int(meets)
        if missing or summary["gate"]["point_pass"] is not (passed == 14):
            raise ValueError(f"{stem}: incomplete gate")
        # In addition to the 14 checks, verify every recovery and model endpoint used below.
        expected = set(FIELDS)
        with (root/(stem+".csv")).open(encoding="utf-8", newline="") as src:
            for row in csv.DictReader(src):
                key = row["scenario"],row["policy"],row["metric"]
                if key not in FIELDS:
                    continue
                if key not in expected or (row["plan"], row["left_arm"], row["right_arm"], row["option"],
                                           int(row["n_subjects"]),int(row["n_pairs"])) != (
                                               plan,arm,"trio","nominal",len(ids),n):
                    raise ValueError(f"{stem}: inconsistent comparison {key}")
                expected.remove(key)
                count = int(totals[j,FIELDS.index(key)])
                if not isclose(float(scale(key[2],n)*count),float(row["difference"]),abs_tol=1e-10,rel_tol=0):
                    raise ValueError(f"{stem}: differing effect {key}")
        if expected:
            raise ValueError(f"{stem}: missing secondary endpoints {expected}")
        proof[arm] = passed
    return proof
