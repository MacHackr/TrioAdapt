"""TA-18 exact case counts at identical scheduling deadlines, kept separate from TA-15."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from itertools import product

from certainty import LEADS
from inference import INTERVALS, MAIN_ZONES, count_at
from metrics import DAY, SCENARIOS
from schedule_cases import DYNAMIC, arms, conditions

PRIORITY = 10
CHOICES = ("up", "down", "openKeep", "locked")
SPLITS = {"offset-low": 9301, "offset-high": 9302}


def action(t):
    if t.action == "keep":
        return "locked" if t.certain == DAY*5 else "openKeep"
    return t.action


def totals(clocks, lead):
    made = [t for t in clocks if t.action != "keep"]
    invited = sum(t.invited(lead) for t in clocks)
    changes = {label: sum(action(t) == label for t in clocks) for label in CHOICES}
    fixed = {name: sum(t.action == name and t.certain >= lead for t in made) for name in ("up", "down")}
    conditional = sum(t.direction >= lead for t in made)
    certain = sum(fixed.values())
    if (len(clocks) != sum(changes.values()) or not certain <= conditional <= len(made) <= invited
            or invited > len(clocks)-changes["locked"]
            or (lead >= 15 and (invited != len(clocks)-changes["locked"] or fixed["up"]))
            or (lead == 0 and not certain == invited == len(made))):
        raise ValueError("Impossible trajectory of the nominal daily clock")
    return dict(days=len(clocks), **changes, edits=len(made), offers=invited, empty=invited-len(made),
                conditional=conditional, certain=certain, certainUp=fixed["up"], certainDown=fixed["down"])


def comparable(a, b, prefix):
    """No rounding to displayed percentages. Both paths have complete coverage."""
    for name in MAIN_ZONES:
        x, y = (count_at(record[prefix+name], INTERVALS) for record in (a, b))
        if (x < y if name == "tir" else x > y):
            return False
    return True


def paired(a, b, lead):
    new, later = a
    old, earlier = b
    if (new["stimuli"] != old["stimuli"] or len(later) != 5 or len(earlier) != 5
            or any(r["coverage"] != 100 or r["plasma_coverage"] != 100 for r in (old, new))):
        raise ValueError("Unmatched opportunity set")
    left = totals(later, lead)
    right = totals(earlier, lead)
    x, y = left["offers"], right["offers"]
    if (left["edits"], right["edits"]) != (new["edits"], old["edits"]):
        raise ValueError("Cannot preserve daily actions")
    simultaneous = x < y and new["edits"] < old["edits"]
    passed = simultaneous and comparable(new, old, "")
    guarded = passed and new["rescues"] <= old["rescues"] and comparable(new, old, "plasma_")
    return dict(daily=5, reference=y, candidate=x, totalDelta=x-5, timingDelta=y-5, sameRuleDelta=x-y,
                fewer=int(x < y), same=int(x == y), more=int(x > y),
                noOffer=int(x == 0), referenceNoOffer=int(y == 0), empty=left["empty"], referenceEmpty=right["empty"],
                edits=new["edits"], referenceEdits=old["edits"], noReferenceEdits=int(old["edits"] == 0),
                fewerEdits=int(new["edits"] < old["edits"]), both=int(simultaneous),
                withCGM=int(passed), withGuard=int(guarded))


def summary(rows):
    if not rows or any(r.keys() != rows[0].keys() for r in rows):
        raise ValueError("Incomplete paired review ledger")
    values = {k: sum(r[k] for r in rows) for k in rows[0]}
    if (values["timingDelta"]+values["sameRuleDelta"] != values["totalDelta"]
            or values["candidate"]-values["edits"] != values["empty"]
            or values["reference"]-values["referenceEdits"] != values["referenceEmpty"]
            or values["fewer"]+values["same"]+values["more"] != len(rows)
            or not 0 <= values["withGuard"] <= values["withCGM"] <= values["both"]
            <= min(values["fewer"], values["fewerEdits"])):
        raise ValueError("Inconsistent burden comparison")
    return values


def slices(plan, data):
    for condition, scenario in product(conditions(plan), (*SCENARIOS, "all")):
        seed = SPLITS.get(condition)
        group = {c: pair for c, pair in data.items() if (seed is None or seed == c.seed)
                 and (scenario == "all" or scenario == c.scenario)}
        subjects = {c.subject for c in group}
        if (not subjects or len({sum(c.subject == i for c in group) for i in subjects}) != 1
                or len({sum(c.arm == arm for c in group) for arm in {c.arm for c in data}}) != 1):
            raise ValueError("Unbalanced trajectory groups")
        yield dict(condition=condition, scenario=scenario, profiles=len(subjects)), group


def contrasts(plan, stage):
    methods = arms(plan)
    if stage == "controllers":
        reference = "ablation" if "ablation" in methods else "combined"
        return [(a, reference) for a in methods if a != reference]
    if stage not in ("trio", "dynamic") or stage == "dynamic" and plan != "primary":
        raise ValueError("No matching reference")
    return list(product(methods, ("trio",) if stage == "trio" else DYNAMIC))


def by_arm(plan, data):
    domains, distribution = [], []
    for label, group in slices(plan, data):
        for arm in sorted({c.arm for c in group}):
            clocks = [t for c, (_, days) in group.items() if c.arm == arm for t in days]
            base = dict(**label, arm=arm, cases=len(clocks)//5)
            if not clocks or len(clocks) % 5:
                raise ValueError("Not a set of full cases")
            for m in LEADS:
                domains.append(dict(**base, lead=m, **totals(clocks, m)))
            times = Counter((action(t), t.certain, t.direction) for t in clocks)
            for (event, elapsed, conditional), value in sorted(times.items()):
                distribution.append(dict(**base, outcome=event, certain=elapsed,
                                         direction=conditional, observations=value))
    return domains, distribution


def compare(plan, stage, data):
    paired_rows, groups = [], []
    for a, b in contrasts(plan, stage):
        pair = {c: (row, data[replace(c, arm=b)]) for c, row in data.items() if c.arm == a}
        if not pair or len(pair) != sum(c.arm == b for c in data):
            raise ValueError("Missing daily pair")
        results = {c: {lead: paired(left, right, lead) for lead in LEADS} for c, (left, right) in pair.items()}
        for c, endpoints in results.items():
            paired_rows.append(dict(arm=a, against=b, subject=c.subject, seed=c.seed, scenario=c.scenario,
                                    lead=PRIORITY, **endpoints[PRIORITY]))
        for label, group in slices(plan, results):
            for m in LEADS:
                group_total = summary([rows[m] for rows in group.values()])
                if m == 0 and group_total["both"] != group_total["fewerEdits"]:
                    raise ValueError("With no lead, offers must reduce to executed changes")
                groups.append(dict(**label, arm=a, against=b, cases=len(group), lead=m, **group_total))
    return groups, paired_rows
