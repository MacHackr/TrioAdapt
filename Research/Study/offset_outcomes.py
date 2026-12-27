"""TA-11 fixed contrasts, profile-paired interventions and estimand checks."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
from itertools import product
import math
from statistics import fmean

from campaign import OFFSETS
from inference import ID, Pair, estimate, exact, key
from metrics import Case, DAY, HOUR, SCENARIOS, START
from offset_check import ARMS, CLOCKS, MULTIPLIER, READINGS, grid, need, unrounded
from offset_exact import gates
from offset_runner import expected
from regime_contrasts import ZONES, event_value, summarize
from regime_reference import SUBSETS

ORIGINAL = (("regime", "trio"), ("adapt", "trio"), ("combined", "trio"),
            ("memory", "trio"), ("regimeMemory", "trio"))
PREDICTIVE = (("adapt", "ablation"), ("regime", "combined"), ("regime", "regimeZero"),
              ("regimeMemory", "memory"), ("regimeMemory", "regime"), ("regimeMemory", "regimeMemoryZero"))
ORDERS = ((9302, 9301), (9301, 9300), (9302, 9300))
OUTCOMES = (*ZONES, "edits", "rescues")
POLICIES = ("fixed", "standard")


def contrasts(original):
    return [(plan, a, b) for plan in OFFSETS if not (original and plan == "offset-neutral")
            for a, b in (ORIGINAL if original else PREDICTIVE)]


def procedures(source, after, original):
    reports, measures, deterioration, intervals, dashboard = [], [], [], [], []
    for plan, a, b in contrasts(original):
        rows, report, losses = summarize(plan, source, after, a, b)
        checks = report["gate"]["checks"]
        exact_tests = gates(plan, source, a, b, report["gate"])
        fields = dict(plan=plan, left_arm=a, right_arm=b)
        if len(losses) != 14 or any(x["n_subjects"] != 4 for x in rows):
            raise ValueError("Four distinct profiles and fourteen full/post cells required")
        reports.append(report)
        measures.extend(rows)
        deterioration.extend(losses)
        intervals.extend({**fields, **r} for r in exact_tests)
        result = dict(**fields, profiles=4, pairs_per_cell=4*len(OFFSETS[plan]),
                      point=sum(x["point_pass"] for x in checks),
                      bootstrap=sum(x["interval"] == "meets" for x in checks),
                      exact_draws=sum(x["interval_pass"] for x in exact_tests),
                      warnings=sum(x["warning"] for x in report["warnings"]))
        dashboard.append(result)
    return reports, measures, deterioration, intervals, dashboard


def match(values, arm, scenario, policy, left, right):
    if (left, right) not in ORDERS or (arm == "trio" and right == 9300):
        raise ValueError("Unplanned comparison of two initial profiles")
    pairs = []
    for subject in CLOCKS:
        case = Case(arm, subject, left, scenario, policy)
        a, b = values[case], values[replace(case, seed=right)]
        if (a["stimuli"], a["coverage"]) != (b["stimuli"], b["coverage"]):
            raise ValueError(f"{case.key}: changed tape across conditions")
        pairs.append(Pair(subject, left, a, b))
    return pairs


def within_profiles(values, after, original):
    """Same model, same tape, same controller and review policy. Vary only the initial condition."""
    results = []
    arms = ("trio",) if original else ARMS
    for arm, scenario, policy in product(arms, SCENARIOS, POLICIES):
        for left, right in ORDERS[:1] if original else ORDERS:
            pairs = match(values, arm, scenario, policy, left, right)
            for label, measure in (("full", exact), ("post", event_value)):
                if label == "post":
                    if scenario not in SUBSETS:
                        continue
                    def period(subject, condition):
                        return after[Case(arm, subject, condition, scenario, policy)]
                    pairs = [replace(p, left=period(p.subject, left), right=period(p.subject, right)) for p in pairs]
                for metric in OUTCOMES:
                    summary = estimate(pairs, [measure(p.left, metric) for p in pairs],
                                       [measure(p.right, metric) for p in pairs])
                    results.append(dict(arm=arm, scenario=scenario, policy=policy, left_condition=left,
                                        right_condition=right, window=label, profiles=4, metric=metric, **summary))
    return results


def profile_counts(values, original):
    """One row per condition and profile. Preserve denominators, blocked edits and missing values."""
    rows = []
    for c, v in values.items():
        if (c.arm == "trio") != original:
            continue
        scheduled = 5 if c.policy == "standard" else 0
        events = {name: int(v[name]) for name in ("edits", "rescues", "reviews_up", "reviews_down",
                  "reviews_blocked", "reviews_limit", "reviews_inadequate", "reviews_stable")}
        triggers = sum(events[k] for k in ("edits", "reviews_blocked", "reviews_limit"))
        if triggers + events["reviews_inadequate"] + events["reviews_stable"] != scheduled:
            raise ValueError("Unaccounted review outcome")
        missing = 6*DAY - round(v["coverage"]*6*DAY/100)
        rows.append(dict(**vars(c), scheduled=scheduled, triggers=triggers, **events, unobserved=missing))
    return rows


def reading_plan():
    return [(c, t) for c in expected(ARMS[4:]) if c.policy == "fixed"
            for t in READINGS if t or c.scenario == "stable"]


def check_error(c, t, row, steady):
    """Tie both targets to the last completed interval, not to the subsequent interval."""
    observed = {k: float(v) for k, v in row.items() if k not in ID and k != "elapsed"}
    if not all(map(math.isfinite, observed.values())) or observed["spread"] < 0:
        raise ValueError("Invalid uncertainty or nonfinite estimate")
    value = grid(steady, c.seed)[10]["hourly"]
    bias = math.log(steady/value)
    change = math.log(need(c.scenario, START+t*HOUR-1))
    errors = dict(bias_error=observed["bias"]-bias, change_error=observed["change"]-change,
                  total_error=observed["bias"]+observed["change"]-(bias+change))
    expected_values = dict(target_bias=bias, target_change=change, **errors)
    if any(not math.isclose(observed[k], x, rel_tol=1e-12, abs_tol=1e-12) for k, x in expected_values.items()):
        raise ValueError("Erroneous paired filter target")
    if c.arm.endswith("Zero") and abs(observed["bias"]) > 1e-12:
        raise ValueError("The zero-bias comparator estimated a nonzero bias")
    return errors


def summarize_errors(rows, profiles=None):
    if profiles is None:
        profiles = {subject: unrounded(subject) for subject in CLOCKS}
    inputs = []
    for s, condition in product(CLOCKS, MULTIPLIER):
        steady = profiles[s]
        rounded = grid(steady, condition)[10]["hourly"]
        inputs.append(dict(subject=s, condition=condition, multiplier=MULTIPLIER[condition], steady=steady,
                           rounded=rounded, relative=rounded/steady-1, target_bias=math.log(steady/rounded)))
    by_time = defaultdict(dict)
    for (c, t), row in zip(reading_plan(), rows, strict=True):
        if (key(row), int(row["elapsed"])) != (c, t):
            raise ValueError("Incomplete or reordered signal measurements")
        errors = check_error(c, t, row, profiles[c.subject])
        group = (c.arm, c.seed, t, c.scenario if t else "warmup")
        by_time[group][c.subject] = errors
    stats = []
    for (arm, condition, elapsed, task), cell in by_time.items():
        if cell.keys() != CLOCKS.keys():
            raise ValueError("Missing or repeated profile")
        for target in ("bias", "change", "total"):
            vector = [row[target+"_error"] for row in cell.values()]
            worst = max(cell, key=lambda x: abs(cell[x][target+"_error"]))
            stats.append(dict(arm=arm, condition=condition, elapsed=elapsed, task=task, target=target,
                              profiles=4, signed=fmean(vector), mae=fmean(map(abs, vector)),
                              rmse=math.sqrt(fmean(x*x for x in vector)), worst_profile=worst,
                              max_abs=max(map(abs, vector))))
    return inputs, stats
