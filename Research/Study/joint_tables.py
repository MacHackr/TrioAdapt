"""TA-15. Collapse paired observations by seed, by profile and jointly across both directions."""
from __future__ import annotations

from collections import Counter
from itertools import product

from joint_cases import BOTH, KINDS, SCENARIOS, average, measure, require
from paired_contrasts import comparisons
from paired_runner import matrix
from schedule_cases import conditions

SLICES = {"offset-low": 9301, "offset-high": 9302}
GROUPS = ("cases", "profiles", "summary", "directions")


def load_matrix(plan, stage):
    """Uses the same immutable ten histories per method and unit as TA-13."""
    units, data = matrix(plan, "controllers")
    base = {(c.subject, c.seed) for c in units}
    if stage != "controllers":
        more, reference = matrix(plan, stage)
        require(base == {(c.subject, c.seed) for c in more}, "Different reference units")
        require(not data.keys() & reference.keys(), "Overlapping reference keys")
        data.update(reference)
    pairs = comparisons(plan, stage)
    require(bool(pairs), "Empty comparison")
    return sorted(base), data, pairs


def subjects(units):
    ids, seeds = (sorted({key[i] for key in units}) for i in [0, 1])
    require(ids and len(units) == len(set(units)) and set(units) == set(product(ids, seeds)),
            "Unbalanced participant and seed pairing")
    return ids


def strata(plan, units):
    subjects(units)
    if plan == "offset":
        require({k[1] for k in units} == set(SLICES.values()), "Only both original start settings")
    for name in conditions(plan):
        seed = SLICES.get(name)
        selected = [k for k in units if seed is None or k[1] == seed]
        require(subjects(selected) == subjects(units), "Empty or unbalanced initial conditions")
        yield name, selected


def event(samples, ids):
    """Per-world distribution; per-profile averages and their all-seed counterpart."""
    observed = {k: v.result for k, v in samples.items()}
    require(subjects(list(observed)) == ids and all(k == v.unit for k, v in samples.items()),
            "Inconsistent world identifiers")
    profiles, evidence = {}, []
    for i in ids:
        same = [value for (subject, _), value in observed.items() if subject == i]
        summary = average(same)
        profiles[i] = summary
        evidence.append(dict(subject=i, **summary.report(),
                             successes=sum(v.goal for v in same), all_seeds=int(all(v.goal for v in same)),
                             reference_active=sum(v.right > 0 for v in same)))
    cases = list(observed.values())
    sums = average(cases)
    require(sums == average(profiles.values()), "Profile and world sums disagree")
    counts = Counter(v.kind for v in cases)
    tally = dict(**sums.report(), profiles=len(profiles),
                 **{k: counts[k] for k in KINDS},
                 reference_active=sum(v.right > 0 for v in cases),
                 six_cases=sum(v.cgm for v in cases), reverse_cases=sum(v.reverse for v in cases),
                 guarded_cases=sum(v.guarded for v in cases), daily_cases=sum(v.daily for v in cases),
                 signal_and_goal=sum(v.left_signal * v.goal for v in cases),
                 mean_profiles=sum(v.goal for v in profiles.values()),
                 all_profiles=sum(x["all_seeds"] for x in evidence))
    require(sum(counts[k] for k in KINDS) == sums.count and
            tally["daily_cases"] <= tally["guarded_cases"] <= tally["fewer_met"] <= tally["reference_active"] and
            tally["reverse_cases"] <= tally["more"] and tally["all_profiles"] <= tally["mean_profiles"],
            "Impossible partition of review and glucose outcomes")
    return evidence, tally, (observed, profiles, sums)


def directions(plus, minus):
    a, left, total_a = plus
    b, right, total_b = minus
    require(a.keys() == b.keys() and left.keys() == right.keys(), "Missing matched direction")
    both = {k: a[k].goal and b[k].goal for k in a}
    profiles = {i: left[i].goal and right[i].goal for i in left}
    result = dict(n=len(a), profiles=len(left), up_and_down=sum(both.values()),
                  up_only=sum(a[k].goal and not b[k].goal for k in a),
                  down_only=sum(b[k].goal and not a[k].goal for k in a),
                  neither=sum(not a[k].goal and not b[k].goal for k in a),
                  reference_active_both=sum(a[k].right > 0 and b[k].right > 0 for k in a),
                  reverse_both=sum(a[k].reverse and b[k].reverse for k in a),
                  guarded_both=sum(a[k].guarded and b[k].guarded for k in a),
                  daily_both=sum(a[k].daily and b[k].daily for k in a),
                  signal_both=sum(a[k].left_signal and b[k].left_signal for k in a),
                  signal_and_goal_both=sum(a[k].left_signal and b[k].left_signal and both[k] for k in a),
                  reference_signal_both=sum(a[k].right_signal and b[k].right_signal for k in a),
                  mean_profiles=sum(profiles.values()),
                  all_profiles=sum(all(both[k] for k in a if k[0] == i) for i in left),
                  cohort=int(total_a.goal and total_b.goal))
    require(sum(result[k] for k in ("up_and_down", "up_only", "down_only", "neither")) == len(a)
            and result["daily_both"] <= result["guarded_both"] <= result["up_and_down"]
            <= result["reference_active_both"] and result["all_profiles"] <= result["mean_profiles"],
            "Impossible joint count")
    return result


def tables(plan, units, data, pairs):
    result = {k: [] for k in GROUPS}
    require(len(pairs) == len(set(pairs)) and pairs, "Duplicate or missing contrasts")
    for left, right in pairs:
        common = dict(plan=plan, method=left, reference=right)
        source = {}
        for scenario in SCENARIOS:
            source[scenario] = {}
            for i, seed in units:
                observation = measure(data, left, right, i, seed, scenario)
                source[scenario][i, seed] = observation
                result["cases"].append(dict(**common, scenario=scenario, subject=i, seed=seed,
                                            stimuli=observation.stimuli, **observation.result.report(daily=True)))
        for group, selected in strata(plan, units):
            key = dict(**common, group=group)
            ids = subjects(selected)
            by_event = {}
            for scenario in SCENARIOS:
                samples = {k: source[scenario][k] for k in selected}
                profiles, row, by_event[scenario] = event(samples, ids)
                for record in profiles:
                    result["profiles"].append(dict(**key, scenario=scenario, **record))
                result["summary"].append(dict(**key, scenario=scenario, **row))
            for tag, up, down in BOTH:
                paired = directions(by_event[up], by_event[down])
                result["directions"].append(dict(**key, duration=tag, **paired))
    return result
