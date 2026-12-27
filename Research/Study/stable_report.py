"""TA-25b. Link complete daily policy bounds to matched stable and changed demand histories."""
from __future__ import annotations

import argparse
from collections import defaultdict

from analyze import RESULTS
from exposure import ARMS
from original_replay import DYNAMIC
from paired_evidence import evidence
from prefix import sha
from review_bounds import GRID, STANDARD
from review_checks import OUTPUT as RULE_OUTPUT, save
from review_sensitivity import COMPARISONS, endpoints, evaluate
from schedule_cases import PLANS
from stable_bounds import group_contrasts, require, summary

OUTPUT = RESULTS / "TA25b"


def members(records, arm):
    units = {}
    for case, detail in records.items():
        if case.arm != arm:
            continue
        key = case.subject, case.seed
        require(key not in units, "Repeated unit")
        sources = detail["sources"]
        invariant = {r["invariant"] for r in sources}
        starts = {r["warmup"] for r in sources}
        require(len(invariant) == len(starts) == 1, "Unmatched history within arm")
        stimuli = {(r["scenario"], r["policy"]): r["stimuli"] for r in sources}
        require(len(stimuli) == len(sources) == 10, "Incomplete ten-world experiment")
        units[key] = (invariant.pop(), stimuli)
    require(units, "Absent arm in TA-13")
    return units


def matched(plan, reference, inputs):
    units = []
    for arm, stage in ((ARMS[plan], "controllers"), (reference, "trio" if reference == "trio" else "dynamic")):
        records, fingerprint = evidence(plan, stage)
        inputs[f"TA13/Measurements/{plan}-{stage}.json"] = fingerprint
        units.append(members(records, arm))
    require(units[0] == units[1], "Different external histories across arms")
    return set(units[0])


def run(plan, reference, write=False):
    inputs, pairs = endpoints(plan, reference)
    data = evaluate(plan, reference, pairs)
    name = plan + "-" + reference
    arm = ARMS[plan]
    # The complete case tables and their companion files must be exactly the released TA-23 outputs.
    save(name, data, dict(plan=plan, arm=arm, reference=reference, default=STANDARD.key,
                          rules=len(GRID), pairs=len(pairs), inputs=inputs), False)
    inputs["TA23/"+name+".json"] = sha((RULE_OUTPUT/(name+".json")).read_bytes())
    all_units = matched(plan, reference, inputs)
    by_group = defaultdict(set)
    for cohort, case, _, _ in pairs:
        by_group[cohort].add((case.subject, case.seed))
    require(set().union(*by_group.values()) == all_units and sum(map(len, by_group.values())) == len(all_units),
            "TA-13 and TA-23 must cover the same units without pooling")
    groups, profiles = [], []
    for cohort, units in sorted(by_group.items()):
        selected = [r for r in data["cases"] if r["group"] == cohort]
        g, p = group_contrasts(selected, sorted(units), cohort, arm, reference)
        groups.extend(g)
        profiles.extend(p)
    result = dict(groups=groups, profiles=profiles, summary=summary(groups))
    facts = dict(plan=plan, arm=arm, reference=reference, rules=len(GRID),
                 members=len(all_units), groups=sorted(by_group), inputs=inputs)
    save(name, result, facts, write, OUTPUT)
    print(name, len(all_units), "matched histories,", len(groups), "direction pairs,", len(profiles), "profile pairs")
    return len(all_units), len(groups), len(profiles)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*PLANS, "all"))
    parser.add_argument("--reference", choices=("trio", *DYNAMIC))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.plan == "all":
        if args.write or args.reference:
            parser.error("Use an individual plan to write a new result or specify a reference")
        totals = tuple(sum(column) for column in zip(*(run(p, r) for p, r in COMPARISONS), strict=True))
        require(totals == (136, 1296, 9072), "Missing matched histories or contrasts")
    else:
        run(args.plan, args.reference or "trio", args.write)


if __name__ == "__main__":
    main()
