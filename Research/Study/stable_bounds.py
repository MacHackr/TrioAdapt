"""TA-25b. Partial identification of a difference from the same stable comparator."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from metrics import SCENARIOS
from review_bounds import GRID, STANDARD, status

WINDOWS = {"sustained": ("up", "down"), "temporary": ("pulseUp", "pulseDown")}
QUESTIONS = ("direct", "extra", "joint")


def require(ok, message):
    if not ok:
        raise ValueError(message)


@dataclass(frozen=True)
class Interval:
    lo: int
    hi: int

    def __post_init__(self):
        require(type(self.lo) is int and type(self.hi) is int and self.lo <= self.hi, "Invalid integer interval")

    def __sub__(self, other):
        return Interval(self.lo-other.hi, self.hi-other.lo)

    def highest(self, other):
        return Interval(max(self.lo, other.lo), max(self.hi, other.hi))

    def fields(self, name):
        return {name+"_lower": self.lo, name+"_upper": self.hi, name+"_result": status(self.lo, self.hi)}


def combined(up, down, stable):
    direct = up.highest(down)
    extra = direct-stable
    joint = direct-Interval(min(0, stable.lo), min(0, stable.hi))
    require(joint == direct.highest(extra), "Identical common control required")
    return dict(direct=direct, extra=extra, joint=joint)


def total(values):
    require(values, "Empty set of matched observations")
    return Interval(sum(x.lo for x in values), sum(x.hi for x in values))


def paired(rule, members, rows):
    # A member is a (subject, seed) pair. Ratings are totals over the same list of members.
    require(members and len(set(members)) == len(members), "Missing or duplicate member")
    require(set(rows) == set(SCENARIOS), "Incomplete scenario coverage")
    results = {}
    for scenario in SCENARIOS:
        trials = rows[scenario]
        require(set(trials) == set(members), "Different members at changed and constant demand")
        for t in trials.values():
            left = Interval(t["left_lower"], t["left_upper"])
            right = Interval(t["right_lower"], t["right_upper"])
            require(0 <= left.lo <= left.hi <= 3 and 0 <= right.lo <= right.hi <= 3, "Outside six-day count")
            require((left-right) == Interval(t["lower"], t["upper"]), "Inconsistent TA-23 difference")
            if rule == STANDARD:
                require(left.lo == left.hi and right.lo == right.hi and t["left_complete"] and t["right_complete"],
                        "Incomplete standard comparison")
        results[scenario] = {m: Interval(trials[m]["lower"], trials[m]["upper"]) for m in members}
    return results


def contrast(values, group_members, info):
    result = []
    stable = total([values["stable"][m] for m in group_members])
    for name, (increase, decrease) in WINDOWS.items():
        up = total([values[increase][m] for m in group_members])
        down = total([values[decrease][m] for m in group_members])
        ranges = dict(stable=stable, up=up, down=down, up_extra=up-stable, down_extra=down-stable,
                      **combined(up, down, stable))
        row = dict(**info, n=len(group_members), window=name)
        for label, interval in ranges.items():
            row.update(interval.fields(label))
        result.append(row)
    return result


def group_contrasts(rows, expected, group, arm, reference):
    require(len(rows) == len(GRID)*len(SCENARIOS)*len(expected), "Wrong trial count")
    shifts = {r.key: r.shifts for r in GRID}
    ledger = defaultdict(lambda: defaultdict(dict))
    for row in rows:
        key = (row["subject"], row["seed"])
        require((row["group"], row["arm"], row["reference"]) == (group, arm, reference), "Different contrast")
        require(row["rule"] in shifts and row["shifts"] == shifts[row["rule"]], "Incorrect threshold shift")
        cell = ledger[row["rule"]][row["scenario"]]
        require(key not in cell, "Repeated comparison")
        cell[key] = row
    require(set(ledger) == {r.key for r in GRID}, "Missing or unregistered rule")
    subjects = sorted({m[0] for m in expected})
    groups, profiles = [], []
    for rule in GRID:
        values = paired(rule, expected, ledger[rule.key])
        info = dict(group=group, arm=arm, reference=reference, rule=rule.key, shifts=rule.shifts)
        groups.extend(contrast(values, expected, info))
        for subject in subjects:
            selection = [m for m in expected if m[0] == subject]
            profiles.extend(contrast(values, selection, dict(**info, subject=subject)))
    return groups, profiles


def summary(rows):
    by_question = defaultdict(list)
    for row in rows:
        for question in QUESTIONS:
            for tag in ("grid", "single", "original"):
                if (tag == "single" and row["shifts"] != 1) or (tag == "original" and row["shifts"] != 0):
                    continue
                key = (row["group"], row["arm"], row["reference"], row["window"], tag, question)
                by_question[key].append(row)
    result = []
    for key, selected in by_question.items():
        group, arm, reference, window, subset, question = key
        expected = {"grid": 81, "single": 8, "original": 1}[subset]
        require(len(selected) == expected and len({r["rule"] for r in selected}) == expected, "Missing rules in summary")
        row = dict(group=group, arm=arm, reference=reference, window=window, subset=subset,
                   question=question, rules=expected)
        bounds = [Interval(r[question+"_lower"], r[question+"_upper"]) for r in selected]
        for field in ("guaranteed", "undetermined", "excluded"):
            row[field] = sum(status(x.lo, x.hi) == field for x in bounds)
        row.update(exact_zero=sum(x.lo == x.hi == 0 for x in bounds),
                   unresolved_zero=sum(x.lo <= 0 <= x.hi and x.lo != x.hi for x in bounds),
                   smallest_lower=min(x.lo for x in bounds), largest_upper=max(x.hi for x in bounds))
        result.append(row)
    return result
