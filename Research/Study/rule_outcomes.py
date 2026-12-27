"""TA-25c. Count exact feedback effects and test every earlier conservative envelope."""
from __future__ import annotations

from dataclasses import replace
from itertools import product

from metrics import Case, DAY, SCENARIOS
from review_bounds import GRID, STANDARD
from stable_bounds import WINDOWS, require

UNITS = tuple(product(range(3, 11), range(4101, 4105)))
ARMS = ("adapt", "trio")
SIGNALS = ("target_min", "low70_min", "low54_min")
MEASURES = (*SIGNALS, *("plasma_"+name for name in SIGNALS), "rescues", "edits")
PAIRS = ("up", "down")
ENCODE = str.maketrans("+-.", "UD.")


def outcomes(path):
    outside, low, very, plasma_out, p_low, p_very, rescues = path.effects[:7]
    n = 6*DAY
    return dict(zip(MEASURES, ((n-outside)*5, low*5, very*5, (n-plasma_out)*5, p_low*5, p_very*5,
                               rescues, path.daily.executed.bit_count()), strict=True))


def in_range(row, name, value):
    require(int(row[name+"lower"]) <= value <= int(row[name+"upper"]), "Contradicts an earlier bound")


def decisions(row, prefix, ticks, amount):
    actions = ticks.actions.translate(ENCODE)
    old = row[prefix+"actions"]
    require(len(actions) == 5 and 1 <= len(old) <= 5 and actions.startswith(old), "Changed a known action")
    flag = row[prefix+"complete"]
    require(flag == "0" or (flag == "1" and len(old) == 5), "Invalid completion flag")
    require(amount == 5-actions.count("."), "Edit sum differs from the event days")
    in_range(row, prefix, amount)
    return actions


def case_row(histories, selected, subject, seed, scenario, rule=None, envelope=None):
    row = dict(subject=subject, seed=seed, scenario=scenario, rule="fixed" if rule is None else rule.key)
    histories_used = []
    for arm, prefix in zip(ARMS, ("left_", "right_"), strict=True):
        c = Case(arm, subject, seed, scenario, "standard")
        if rule is None:
            item = histories[replace(c, policy="fixed")]
            ticks = item.daily
        else:
            item, ticks = selected[c][rule]
            if rule == STANDARD:
                require(item is histories[c] and ticks == item.daily, "Changed the historical daily rule")
        require(ticks.actions == item.daily.actions, "Mismatched action trace")
        histories_used.append(item)
        values = outcomes(item)
        row[arm+"_source"] = item.source
        row[arm+"_actions"] = (decisions(envelope, prefix, ticks, values["edits"])
                               if rule is not None else ticks.actions.translate(ENCODE))
        row[arm+"_events"] = "/".join(ticks.events)
        row.update({arm+"_"+field: value for field, value in values.items()})
    require(histories_used[0].row["stimuli"] == histories_used[1].row["stimuli"], "Nonpaired external inputs")
    if rule is not None:
        in_range(envelope, "", row["adapt_edits"]-row["trio_edits"])
    return row


def totals(rows):
    require(len(rows) == len(UNITS) and {(r["subject"], r["seed"]) for r in rows} == set(UNITS),
            "Need all 32 distinct members")
    key = rows[0]["rule"], rows[0]["scenario"]
    require(all((r["rule"], r["scenario"]) == key for r in rows), "Mixed scenario or rule")
    result = dict(rule=key[0], scenario=key[1], n=len(rows))
    for measure in MEASURES:
        a, b = (sum(r[arm+"_"+measure] for r in rows) for arm in ARMS)
        result.update({"adapt_"+measure: a, "trio_"+measure: b, "delta_"+measure: a-b})
    return result


def gates(groups, daily):
    result = {}
    for direction in PAIRS:
        record = groups[direction]
        for field in SIGNALS:
            value = record["delta_"+field]
            result[direction+"_"+field] = int(value >= 0 if field == "target_min" else value <= 0)
        if daily:
            result[direction+"_edits"] = int(record["delta_edits"] < 0)
    return result


def verify_contrast(rule, window, groups, envelope):
    increase, decrease = WINDOWS[window]
    u, d, k = (groups[event]["delta_edits"] for event in (increase, decrease, "stable"))
    direct = max(u, d)
    extra = max(u-k, d-k)
    joint = max(u, d, u-k, d-k)
    results = dict(stable=k, up=u, down=d, up_extra=u-k, down_extra=d-k, direct=direct, extra=extra, joint=joint)
    for field, value in results.items():
        in_range(envelope, field+"_", value)
    prior = envelope["joint_result"]
    require(prior in ("guaranteed", "excluded", "undetermined"), "Unknown earlier conclusion")
    require(prior == "undetermined" or (prior == "guaranteed") == (joint < 0), "Earlier joint conclusion violated")
    return dict(rule=rule.key, shifts=rule.shifts, window=window, **results,
                direct_pass=int(direct < 0), extra_pass=int(extra < 0), joint_pass=int(joint < 0), prior=prior)


def compute(histories, selected, old_cases, old_groups):
    assignments, summaries, comparisons, checks = [], [], [], []
    require(len(old_cases) == 12960 and len(old_groups) == 162, "Incomplete bounds")
    fixed = {}
    for scenario in SCENARIOS:
        rows = [case_row(histories, selected, s, r, scenario) for s, r in UNITS]
        fixed[scenario] = totals(rows)
        summaries.append(fixed[scenario])
    unchanged = gates(fixed, False)
    for rule in GRID:
        daily = {}
        for scenario in SCENARIOS:
            rows = [case_row(histories, selected, s, r, scenario, rule, old_cases[rule.key, s, r, scenario])
                    for s, r in UNITS]
            assignments.extend(rows)
            daily[scenario] = totals(rows)
            summaries.append(daily[scenario])
        for window in WINDOWS:
            comparisons.append(verify_contrast(rule, window, daily, old_groups[rule.key, window]))
        varying = gates(daily, True)
        result = dict(rule=rule.key, shifts=rule.shifts, fixed=sum(unchanged.values()), daily=sum(varying.values()),
                      total=sum(unchanged.values())+sum(varying.values()))
        result.update({"fixed_"+k: v for k, v in unchanged.items()})
        result.update({"daily_"+k: v for k, v in varying.items()})
        checks.append(result)
    require(sum(c["prior"] == "undetermined" for c in comparisons) == 18, "Undetermined denominator changed")
    require(next(r for r in checks if r["rule"] == STANDARD.key)["total"] == 12, "Did not recover TA-01")
    return dict(assignments=assignments, groups=summaries, comparisons=comparisons, criteria=checks)
