"""TA-23. Apply the same 81 count thresholds to both sides of each complete closed-loop contrast."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import replace

from analyze import RESULTS
from exposure import ARMS, read, source
from metrics import SCENARIOS
from original_replay import DYNAMIC, matrix
from review_bounds import GRID, STANDARD, archived, both, identify, status
from review_checks import save
from schedule_cases import PLANS, validate_pair

COMPARISONS = tuple((plan, "trio") for plan in PLANS) + tuple(("primary", ref) for ref in DYNAMIC)
# L, V, H, maximum L. A sequence beginning with a sign can be interpreted as a spreadsheet formula.
DISPLAY = str.maketrans("+-.", "UD.")


def sources(case, data):
    validate_pair(case, data)
    return archived(data[replace(case, policy="standard")], "standard"), archived(data[case], "fixed")


def endpoints(plan, reference, root=RESULTS):
    if (plan, reference) not in COMPARISONS:
        raise ValueError("Unplanned comparison")
    inputs = {}
    spec = matrix(plan, reference)
    right = read(root, spec, inputs)
    left = read(root, source(plan), inputs)
    pairs = []
    for case in spec[1]:
        if case.policy != "fixed":
            continue
        counterpart = replace(case, arm=ARMS[plan])
        if left[counterpart]["stimuli"] != right[case]["stimuli"]:
            raise ValueError(f"{case.key}: incomparable stimuli")
        group = {9301: "offset-low", 9302: "offset-high"}[case.seed] if plan == "offset" else plan
        pairs.append((group, case, sources(counterpart, left), sources(case, right)))
    if 2*len(pairs) != len(spec[1]):
        raise ValueError("Incomplete matrix")
    return inputs, pairs


def bounds(left, right):
    low = left.lower - right.upper
    high = left.upper - right.lower
    return dict(lower=low, upper=high, result=status(low, high))


def side(prefix, path):
    return {prefix + k: v for k, v in dict(actions=path.actions.translate(DISPLAY),
                                           complete=int(path.complete), first_change=path.first_change,
                                           lower=path.lower, upper=path.upper).items()}


def detail(info, case, left, right, rule):
    a, b = identify(left, rule), identify(right, rule)
    if rule == STANDARD:
        for path, evidence in ((a, left[0]), (b, right[0])):
            path.verify(evidence)
            if path.first_change or not path.complete or path.lower != path.upper:
                raise ValueError("Daily baseline not recovered exactly")
    return dict(**info, scenario=case.scenario, subject=case.subject, seed=case.seed,
                **side("left_", a), **side("right_", b), **bounds(a, b))


def aggregate(info, scenario, rows):
    if not rows or len(set((r["subject"], r["seed"]) for r in rows)) != len(rows):
        raise ValueError("Missing or repeated scenario")
    result = dict(**info, scenario=scenario, n=len(rows))
    for label in ("left_", "right_"):
        for field in ("lower", "upper", "complete"):
            result[label + field] = sum(r[label + field] for r in rows)
        result[label + "changed"] = sum(r[label + "first_change"] != 0 for r in rows)
        result[label + "count_exact"] = sum(r[label + "lower"] == r[label + "upper"] for r in rows)
    result["both_complete"] = sum(r["left_complete"] and r["right_complete"] for r in rows)
    for k in ("lower", "upper"):
        result[k] = sum(r[k] for r in rows)
    if (result["lower"] != result["left_lower"] - result["right_upper"]
            or result["upper"] != result["left_upper"] - result["right_lower"]):
        raise ValueError("Inconsistent totals")
    result["result"] = status(result["lower"], result["upper"])
    return result


def joint(info, groups):
    if set(groups) != set(SCENARIOS) or len({r["n"] for r in groups.values()}) != 1:
        raise ValueError("Missing or unbalanced scenarios")
    fields = {}
    for key in ("up", "down"):
        for name in ("lower", "upper", "result"):
            fields[key + "_" + name] = groups[key][name]
    return dict(**info, **fields, result=both(fields["up_result"], fields["down_result"]))


def evaluate(plan, reference, pairs):
    details, groups, decisions = [], [], []
    ordered = defaultdict(list)
    for cohort, case, left, right in pairs:
        ordered[cohort].append((case, left, right))
    names = {"offset-low", "offset-high"} if plan == "offset" else {plan}
    if set(ordered) != names:
        raise ValueError("Unexpected group")
    for group, rows in ordered.items():
        for rule in GRID:
            info = dict(group=group, arm=ARMS[plan], reference=reference, rule=rule.key, shifts=rule.shifts)
            for_scenario = defaultdict(list)
            for case, left, right in rows:
                row = detail(info, case, left, right, rule)
                details.append(row)
                for_scenario[case.scenario].append(row)
            totals = {s: aggregate(info, s, for_scenario[s]) for s in SCENARIOS}
            groups.extend(totals.values())
            decisions.append(joint(info, totals))
    return dict(cases=details, groups=groups, joint=decisions)


def run(plan, reference, write=False):
    inputs, pairs = endpoints(plan, reference)
    data = evaluate(plan, reference, pairs)
    name = plan + "-" + reference
    save(name, data, dict(plan=plan, arm=ARMS[plan], reference=reference, default=STANDARD.key,
                          rules=len(GRID), pairs=len(pairs), inputs=inputs), write)
    print(name, len(pairs), "paired scenarios,", len(data["cases"]), "variants verified")
    return len(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*PLANS, "all"))
    parser.add_argument("--reference", choices=("trio", *DYNAMIC))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.plan == "all":
        if args.write or args.reference:
            parser.error("Use an individual plan to write a new result or specify a reference")
        if sum(run(plan, ref) for plan, ref in COMPARISONS) != 680:
            raise ValueError("Missing planned comparison")
    else:
        run(args.plan, args.reference or "trio", args.write)


if __name__ == "__main__":
    main()
