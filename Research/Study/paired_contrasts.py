"""TA-13 paired descriptive contrasts. Always compare fixed profiles except at the pulse review."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from inference import Pair, estimate
from metrics import DAY, HOUR, WINDOW
from paired_evidence import require
from paired_runner import methods
from paired_tables import (absolute, by, cohorts, factor_keys, one,
                           review_outcomes, window, windows)
from paired_time import CUTS, EVENTS, LEVELS, PULSES


def comparisons(plan, stage):
    treatments = methods(plan, "controllers")
    active = methods(plan, stage)
    if stage == "trio":
        return [(arm, "trio") for arm in treatments]
    if stage == "dynamic":
        return [("adapt", arm) for arm in active]
    pairs = [("adapt", "ablation"), ("combined", "adapt"), ("memory", "combined"),
             ("regime", "combined"), ("regimeMemory", "regime"), ("regimeMemory", "memory")]
    return [(x,y) for x,y in pairs if {x,y} <= set(treatments)]


def values(group, s):
    """Complete vectors only. An unresolved duration contributes its full horizon."""
    out = {}
    factors = one(group, "factors", scenario=s)
    for scale, event, horizon in factor_keys(s):
        name = scale+"_"+event
        ticks = factors[name]
        out["factor", name, "restricted_h"] = Fraction(horizon if ticks is None else ticks, HOUR)
        out["factor", name, "censored"] = int(ticks is None)
        out["factor", name, "by24"] = int(ticks is not None and ticks <= DAY)
    for level, cut in product(LEVELS, CUTS):
        row = one(group, "distances", scenario=s, level=level, limit=cut)
        tag = f"{level}_{cut}"
        out["distance", tag, "restricted_h"] = Fraction(row["restricted"], HOUR)
        out["distance", tag, "censored"] = row["unresolved"]
        if cut == 10:
            for k in ("absolute", "difference", "peak", "clean", "relapse", "by24", "by48", "by72", "by120"):
                out["distance", tag, k] = row[k]
            out["distance", tag, "violation_pct"] = Fraction(100*row["violations"], row["windows"])
    bins = by(group, "blocks", scenario=s)
    for tag, start, end in windows(s):
        subset = [r for r in bins if start <= r["begin"] < end]
        require(len(subset)*WINDOW == end-start)
        for k, v in absolute(subset, WINDOW).items():
            out["fixed", tag, k] = v
    if s in PULSES:
        r = one(group, "reviews", scenario=s)
        for k in ("changed", "different_end", "edits"):
            out["daily", "profile", k] = r[k]
        out["daily", "profile", "next_opposite"] = int(r["changed"] and
                r["next_direction"] is not None and r["next_direction"] != r["first"])
        for k, v in review_outcomes([r]).items():
            if k.startswith("delta_"):
                out["daily", "first_post_vs_fixed", k[6:]] = v
    return out


@dataclass(frozen=True)
class Endpoint:
    invariant: str
    stimuli: tuple[str, ...]
    metrics: dict


def prepare(group):
    external = {r["invariant"] for r in group["sources"]}
    require(len(external) == 1)
    return Endpoint(external.pop(), tuple(r["stimuli"] for r in group["sources"]),
                    {s:values(group, s) for s in EVENTS})


def match(left, right, scenario):
    if not left or set(left) != set(right):
        raise ValueError("Unbalanced paired-time populations")
    pairs = []
    for subject, seed in sorted(left):
        a, b = left[subject, seed], right[subject, seed]
        if a.stimuli != b.stimuli or a.invariant != b.invariant:
            raise ValueError("Nonshared exogenous conditions across controllers")
        x, y = a.metrics[scenario], b.metrics[scenario]
        require(x.keys() == y.keys())
        pairs.append(Pair(subject, seed, x, y))
    return pairs


def contrasts(pairs):
    for k in pairs[0].left:
        summary = estimate(pairs, [r.left[k] for r in pairs], [r.right[k] for r in pairs])
        yield dict(endpoint=k[0], window=k[1], metric=k[2], **summary)


def harms(pair, tag, level):
    def difference(metric):
        k = ("fixed", tag, metric)
        return pair.left[k]-pair.right[k]
    tir = difference(level+"_tir") < 0
    low = difference(level+"_tbr70") > 0
    very = difference(level+"_tbr54") > 0
    rescues = difference("rescues") > 0
    return dict(less_tir=tir, more_tbr70=low, more_tbr54=very, more_rescues=rescues,
                glucose_worse=tir or low or very, any_worse=tir or low or very or rescues)


def losses(pairs, s):
    tag = "post" if window(s) else "full"
    for level in LEVELS:
        results = []
        for pair in pairs:
            k = ("distance", level+"_10", "restricted_h")
            x, y = pair.left[k], pair.right[k]
            harm = harms(pair, tag, level)
            resolved = pair.left["distance", level+"_10", "censored"] == 0
            earlier = x < y
            smaller = pair.left["distance", level+"_10", "absolute"] < pair.right["distance", level+"_10", "absolute"]
            results.append(dict(**harm, earlier=earlier, earlier_worse=earlier and harm["any_worse"],
                                earlier_glucose_worse=earlier and harm["glucose_worse"],
                                smaller=smaller, smaller_worse=smaller and harm["any_worse"],
                                resolved=resolved, resolved_worse=resolved and harm["any_worse"]))
        yield dict(window=tag, level=level, limit=10, **{k:sum(r[k] for r in results) for k in results[0]})


def compare(plan, stage, worlds):
    by_arm = {}
    for c, group in worlds.items():
        by_arm.setdefault(c.arm, {})[c] = prepare(group)
    effects, counts = [], []
    for x, y in comparisons(plan, stage):
        left = dict(cohorts(plan, by_arm[x]))
        right = dict(cohorts(plan, by_arm[y]))
        require(left.keys() == right.keys())
        for cohort, s in product(left, EVENTS):
            pairs = match(left[cohort], right[cohort], s)
            base = dict(cohort=cohort, left_arm=x, right_arm=y, scenario=s, pairs=len(pairs),
                        profiles=len({r.subject for r in pairs}))
            effects.extend(dict(**base, **row) for row in contrasts(pairs))
            counts.extend(dict(**base, **row) for row in losses(pairs, s))
    require(effects and counts)
    return dict(effects=effects, losses=counts)
