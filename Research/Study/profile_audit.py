"""TA-19: compare exact bootstrap tails and simultaneous outcomes to the first archived estimates."""
from __future__ import annotations

import csv
from fractions import Fraction
import json

import numpy as np

from profile_records import N, conditions, counts, digest, result_path
from profile_space import (DRAWS, ENDPOINTS, RULES, SEED, approximate, bounds, condition,
                           distribution, exhaustive, passes, verdict)


def factor(metric, cases):
    return Fraction(1, cases) if metric == "edits" else Fraction(100, N*cases)


def read_previous(root, plan, arm, against):
    stem = result_path(plan, arm, against)
    hashes = {stem+ext: digest(root/(stem+ext)) for ext in (".csv", ".json")}
    with (root/(stem+".csv")).open(newline="", encoding="utf-8") as src:
        relevant = {}
        for r in csv.DictReader(src):
            k = r["scenario"], r["policy"], r["metric"]
            if k not in ENDPOINTS:
                continue
            if (k in relevant or (r["plan"], r["left_arm"], r["right_arm"], r["option"]) !=
                    (plan, arm, against, "nominal")):
                raise ValueError(f"{stem}: duplicate or mismatched comparison at {k}")
            relevant[k] = r
    report = json.loads((root/(stem+".json")).read_bytes())
    reference = dict(method="paired percentile linear", n=DRAWS, seed=SEED, unit="subject")
    if (set(relevant) != set(ENDPOINTS) or report["bootstrap"] != reference
            or (report["plan"], report["left"], report["right"]) != (plan, arm, against)):
        raise ValueError(f"{stem}: the archived comparison or its settings are incomplete")
    return relevant, report["gate"], hashes


def check_tables(details, expected, archived, gate, cases):
    if gate != dict(checks=expected, point_pass=all(x["point_pass"] for x in expected),
                    interval_pass=all(x["interval"] == "meets" for x in expected)):
        raise ValueError("A previous gate decision, mean or interval endpoint differs")
    for item, key in zip(details, ENDPOINTS, strict=True):
        row = archived[key]
        if (int(row["n_subjects"]) != 8 or int(row["n_pairs"]) != cases
                or any(float(row[k]) != item[k] for k in ("left", "right", "difference", "lo", "hi",
                                                         "profiles_lower", "profiles_equal", "profiles_higher"))):
            raise ValueError(f"{key}: the displayed paired metrics cannot be reproduced")


def summarize(counts_by_arm, ids, seeds, label):
    """Use one common matrix multiplication for all endpoints including both edit criteria."""
    x, y = counts_by_arm
    persons = len(ids)
    cases = persons*len(seeds)
    if persons != 8 or x.shape != y.shape or x.shape != (persons, len(ENDPOINTS)) or cases <= 0:
        raise ValueError("Complete balanced groups with all fourteen outcomes required")
    ticks = x-y
    exact = exhaustive(persons)
    original = approximate(persons)
    weighted = exact.sums(ticks)
    sampled = original.sums(ticks)
    all_people = ticks.sum(axis=0)
    if not np.array_equal(exact.frequency @ weighted, all_people * exact.draws):
        raise ValueError("The exact mean changed during reweighting")
    exclusions = all_people - ticks
    flags = passes(exclusions)
    previous = []
    details, persons_out = [], []
    names = []
    for j, ((event, policy, name), rule) in enumerate(zip(ENDPOINTS, RULES, strict=True)):
        short = f"{event}_{policy}_{name}"
        names.append(short)
        left, right = int(x[:, j].sum()), int(y[:, j].sum())
        margin = left-right
        scale = factor(name, cases)
        lo, hi = bounds(sampled[:, j], original.frequency)
        low, high = bounds(weighted[:, j], exact.frequency)
        check = dict(scenario=event, policy=policy, metric=name, rule=rule,
                     difference=float(margin*scale), lo=float(lo*scale), hi=float(hi*scale),
                     point_pass=condition(rule, margin), interval=verdict(rule, lo, hi))
        previous.append(check)
        judgment = verdict(rule, low, high)
        details.append(dict(**label, **check, left=float(left*scale), right=float(right*scale),
                            exact_lo=float(low*scale), exact_hi=float(high*scale), exact_interval=judgment,
                            differs=int(judgment != check["interval"]),
                            profiles_lower=int((ticks[:, j] < 0).sum()), profiles_equal=int((ticks[:, j] == 0).sum()),
                            profiles_higher=int((ticks[:, j] > 0).sum()),
                            leave_met=int(flags[:, j].sum()), leave_reversed=int((flags[:, j] != check["point_pass"]).sum())))
    for i, subject in enumerate(ids):
        row = dict(**label, subject=subject, seeds=len(seeds), contribution_met=int(passes(ticks[i:i+1]).sum()),
                   leave_met=int(flags[i].sum()), leave_all=int(flags[i].all()),
                   leave_fails="|".join(name for name, ok in zip(names, flags[i], strict=True) if not ok))
        for j, name in enumerate(names):
            row[name] = int(ticks[i, j])
            row["leave_"+name] = float(int(exclusions[i, j])*factor(ENDPOINTS[j][2], cases-len(seeds)))
        persons_out.append(row)
    hist = [dict(**label, method=m, **distribution(values, grid.frequency))
            for m, values, grid in (("ordered", weighted, exact), ("sampled", sampled, original))]
    reduced = dict(**label, profiles=persons, cases=cases, point=sum(int(d["point_pass"]) for d in details),
                   intervals=sum(d["interval"] == "meets" for d in details),
                   exact_intervals=sum(d["exact_interval"] == "meets" for d in details),
                   different_intervals=sum(d["differs"] for d in details),
                   leave_all=sum(d["leave_all"] for d in persons_out),
                   leave_min=min(d["leave_met"] for d in persons_out), leave_max=max(d["leave_met"] for d in persons_out),
                   ordered_all=hist[0]["all14"], ordered_draws=hist[0]["draws"],
                   sampled_all=hist[1]["all14"], sampled_draws=hist[1]["draws"])
    return dict(summary=[reduced], conditions=details, profiles=persons_out, distributions=hist), previous


def audit(plan, stage, records, arm, against, root):
    _, ids, seeds = conditions(plan, stage)
    raw = [counts(records, a, ids, seeds) for a in (arm, against)]
    label = dict(plan=plan, stage=stage, arm=arm, against=against)
    world, expected = summarize(raw, ids, seeds, label)
    archived, gate, hashes = read_previous(root, plan, arm, against)
    try:
        check_tables(world["conditions"], expected, archived, gate, len(ids)*len(seeds))
    except ValueError as exc:
        raise ValueError(f"{plan}/{arm} vs {against}: earlier report inconsistent") from exc
    return world, hashes
