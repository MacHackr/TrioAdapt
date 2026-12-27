"""TA-12 exact per-world bounds. No hypothetical future bits are supplied to a causal controller."""
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction

from necessity import (FULL, LENSES, N, TARGETS, bounds, classify, meets, minimum, partition, relation)
from schedule_cases import conditions, validate_pair

DIFFERENCES = ("tir", "tbr70", "tbr54", "plasma_tir", "plasma_tbr70", "plasma_tbr54", "rescues")
CATEGORIES = ("fewer", "more", "equal", "overlap", "open", "impossible")


def deltas(a, b):
    # TIR is represented by its complement. Low and very low both include ticks below 54.
    return tuple((b[k] - a[k]) if k in (0, 3) else (a[k] - b[k]) for k in range(7))


def quantity(metric, total, n):
    if n <= 0 or metric not in DIFFERENCES:
        raise ValueError("Nonempty section of observed outcomes required")
    return float(Fraction(total, n) if metric == "rescues" else Fraction(total*100, N*n))


def verify_branches(branches, x, y, edits):
    mapping = partition(branches)
    if mapping[0].loss != x or mapping[FULL].loss != y or mapping[FULL].executed.bit_count() != edits:
        raise ValueError("Counterfactual endpoints missed the previously witnessed controls")
    if not edits and len(branches) != 1:
        raise ValueError("A first edit appeared despite a completely quiet daily schedule")


def resolve(a, b, cost, target, lens, branches):
    estimate = bounds(a, b, cost, target, lens)
    if branches is None:
        return estimate, estimate, None, None, None
    outcome, mask, valid, patterns = minimum(branches, target, lens)
    if estimate.resolved and (not outcome.resolved or not estimate.minimum <= outcome.minimum <= estimate.maximum):
        raise ValueError("Schedule enumeration disagrees with certified bounds")
    if estimate.status == "impossible" and outcome.resolved:
        raise ValueError("Resolved an infeasible case without an executed change")
    if estimate.status == "open" and outcome.resolved and outcome.minimum == 0:
        raise ValueError("An unobserved zero-edit solution is impossible")
    return estimate, outcome, mask, valid, patterns


def pair(case, values, reference, branches=None):
    """Report each world. Never discard unreachable or unresolved cases."""
    baseline = replace(case, arm="trio")
    if values[case]["stimuli"] != reference[baseline]["stimuli"]:
        raise ValueError("Target and candidate must share all external stimuli")
    x, y, k = validate_pair(case, values)
    x0, y0, k0 = validate_pair(baseline, reference)
    if branches is not None:
        verify_branches(branches, x, y, k)
    elif case.arm not in ("trio", "logarithmic", "sigmoid"):
        raise ValueError("Complete schedule classes are required for every predictive arm")
    rows = []
    for lens in LENSES:
        ref = bounds(x0, y0, k0, y0, lens)
        for goal in TARGETS:
            if goal == "own" and case.arm == "trio":
                continue
            target = y if goal == "own" else y0
            limit, best, mask, n, patterns = resolve(x, y, k, target, lens, branches)
            if goal == "own":
                comparison = "own"
            elif case.arm == "trio":
                comparison = "reference"
            else:
                comparison = classify(best, ref)
            item = dict(arm=case.arm, subject=case.subject, seed=case.seed, scenario=case.scenario,
                        goal=goal, lens=lens, daily_edits=k, reference_edits=k0, fixed_meets=int(meets(x, target, lens)),
                        daily_meets=int(meets(y, target, lens)), fixed_vs_daily=relation(x, y, lens),
                        bound=limit.status, lower=limit.minimum, upper=limit.maximum, best=best.status,
                        best_low=best.minimum, best_high=best.maximum, reference_low=ref.minimum,
                        reference_high=ref.maximum, witness=mask, feasible=n, patterns=patterns, comparison=comparison)
            if item["fixed_meets"] != int(best.status == "zero"):
                raise ValueError("Fixed outcome and zero-edit eligibility disagree")
            for label, other in (("daily", y), ("target", target)):
                item.update({f"ticks_{label}_{m}": v for m, v in zip(DIFFERENCES, deltas(x, other), strict=True)})
            rows.append(item)
    return rows


def summarize(rows, n):
    if not rows or len(rows) != n or len({(r["subject"], r["seed"]) for r in rows}) != n:
        raise ValueError("Complete paired cell required")
    key = ("arm", "scenario", "goal", "lens")
    if len({tuple(r[k] for k in key) for r in rows}) != 1:
        raise ValueError("Mixed comparison groups")
    def total(k):
        return None if any(r[k] is None for r in rows) else sum(r[k] for r in rows)
    def histogram(field, categories):
        groups = Counter(r[field] for r in rows)
        if set(groups)-set(categories):
            raise ValueError("Unknown group")
        return {f"{field}_{item}": groups[item] for item in categories}
    results = {k: rows[0][k] for k in key}
    counts = ("daily_edits", "reference_edits", "fixed_meets", "daily_meets", "reference_low", "reference_high")
    results.update(profiles=len({r["subject"] for r in rows}), histories=n, **{k: total(k) for k in counts})
    results.update(fixed_percent=100*results["fixed_meets"]/n,
                   edits_avoided_by_fixed=sum(r["daily_edits"] for r in rows if r["fixed_meets"]),
                   fixed_despite_edits=sum(r["fixed_meets"] and r["daily_edits"] > 0 for r in rows))
    for label in ("bound", "best"):
        results.update(histogram(label, ("zero", "exact", "bounded", "open", "impossible")))
    for name in ("lower", "upper", "best_low", "best_high"):
        # A lower bound in an open case is conditional on existence. Do not mix with feasible totals.
        upper = "upper" if name in ("lower", "upper") else "best_high"
        results[name] = total(name) if total(upper) is not None else None
    own = results["goal"] == "own" or results["arm"] == "trio"
    for label, lo, hi in (("bound", "lower", "upper"), ("best", "best_low", "best_high")):
        results[label+"_avoidable_min"] = total("daily_edits")-results[hi] if own else None
        results[label+"_avoidable_max"] = total("daily_edits")-results[lo] if own else None
    results.update(histogram("fixed_vs_daily", ("fixed", "daily", "equal", "mixed")))
    results.update(histogram("comparison", (*CATEGORIES, "reference", "own")))
    for label in ("daily", "target"):
        for measure in DIFFERENCES:
            value = total(f"ticks_{label}_{measure}")
            results[f"vs_{label}_{measure}"] = quantity(measure, value, n)
    return results


def groups(plan, pairs, n):
    results = []
    for sub in conditions(plan):
        subset = {"offset-low": 9301, "offset-high": 9302}.get(sub)
        cells = defaultdict(list)
        for row in pairs:
            if subset is not None and row["seed"] != subset:
                continue
            key = row["arm"], row["scenario"], row["goal"], row["lens"]
            cells[key].append(row)
        for members in cells.values():
            results.append(dict(plan=sub, **summarize(members, n if subset is None else n//2)))
    return results
