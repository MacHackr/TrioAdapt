"""TA-13 summaries. Every arm and every disturbance retains its own stable counterfactual."""
from __future__ import annotations

from fractions import Fraction
from itertools import product
from statistics import fmean, median

from metrics import DAY, HOUR, WINDOW
from paired_evidence import FORKS, LIMIT, require
from paired_time import CHECKS, CUTS, DIRECTIONS, EVENTS, INDICATORS, LEVELS, N, PULSES
from paired_trace import OUTCOMES, POLICIES
from schedule_cases import conditions

SCALES = ("prior", "twin")
MEASURES = ("forks", "reviews", "factors", "distances", "blocks", "absolute")
RETURN = "return"


def cohorts(plan, worlds):
    """Retain the correlation between the two initial conditions of each TA-11 profile."""
    for name in conditions(plan):
        seed = {"offset-low":9301, "offset-high":9302}.get(name)
        rows = {(k.subject, k.seed):v for k, v in worlds.items() if seed is None or k.seed == seed}
        require(rows and len(rows) == sum(seed is None or k.seed == seed for k in worlds))
        profiles = {i for i, _ in rows}
        require(len({sum(s == i for s, _ in rows) for i in profiles}) == 1)
        if name == "offset":
            require(set(rows) == set(product(profiles, (9301, 9302))))
        yield name, rows


def by(group, name, **criteria):
    return [r for r in group[name] if all(r[k] == v for k, v in criteria.items())]


def one(group, name, **criteria):
    row, = by(group, name, **criteria)
    return row


def window(scenario):
    return DAY if scenario in PULSES else 0


def absolute(rows, ticks, source="", target=""):
    """Percentages use exact counts. A missing subgroup must stay empty, even for rescues."""
    n = len(rows)*ticks
    result = {target+"rescues":sum(r[source+"rescues"] for r in rows) if n else None}
    for level in LEVELS:
        for k, name in zip(INDICATORS, OUTCOMES, strict=True):
            count = sum(r[source+level+"_"+k] for r in rows)
            result[target+level+"_"+name] = Fraction(count*100, n) if n else None
    return result


def numeric(row):
    return {k:float(v) if isinstance(v, Fraction) else v for k, v in row.items()}


def clock(values, horizon, deadlines, tick_hours=True):
    """Restricted mean uses all observations. Event quantiles use only events."""
    seen = [x for x in values if x is not None]
    require(values and all(0 <= x <= horizon for x in seen))
    n = len(values)
    missed = n-len(seen)
    scale = HOUR if tick_hours else 1
    def label(d):
        return f"by{d}" if tick_hours else f"by{5*d}min"
    return dict(horizon=horizon, observed=len(seen), censored=missed,
                restricted=(sum(seen)+missed*horizon)/n,
                first=min(seen) if seen else None, last=max(seen) if seen else None,
                median_observed=median(seen) if seen else None,
                **{label(d):sum(t <= d*scale for t in seen) if d*scale <= horizon else None for d in deadlines})


def forks(groups):
    for scenario, policy in product(PULSES, POLICIES):
        rows = [one(g, "forks", scenario=scenario, policy=policy) for g in groups]
        for field in FORKS:
            out = clock([r[field] for r in rows], LIMIT, (1, 3, 6, 12, 24), tick_hours=False)
            yield dict(scenario=scenario, policy=policy, field=field,
                       at_sensor=sum(r[field] is not None and r[field] == r["sensor"] for r in rows), **out)


def factor_keys(scenario):
    for scale in SCALES:
        yield scale, "response", DAY if scenario in PULSES else N
        if scenario in PULSES:
            yield scale, RETURN, LIMIT


def factors(groups):
    for scenario in EVENTS:
        rows = [one(g, "factors", scenario=scenario) for g in groups]
        for scale, event, horizon in factor_keys(scenario):
            times = [r[scale+"_"+event] for r in rows]
            eligible = [r[scale+"_response"] is not None for r in rows]
            dual = sum(yes and t is not None for yes, t in zip(eligible, times, strict=True))
            yield dict(scenario=scenario, scale=scale, event=event,
                       responses=sum(eligible), responses_and_return=dual if event == RETURN else None,
                       **clock(times, horizon, (6, 12, *CHECKS, 144)))


def distances(groups):
    for scenario, level, limit in product(EVENTS, LEVELS, CUTS):
        rows = [one(g, "distances", scenario=scenario, level=level, limit=limit) for g in groups]
        start = window(scenario)
        out = clock([r["permanent"] for r in rows], N-start, CHECKS)
        require(out["censored"] == sum(r["unresolved"] for r in rows))
        require(out["restricted"] == fmean(r["restricted"] for r in rows))
        yield dict(scenario=scenario, level=level, limit=limit, begin=start,
                   windows=sum(r["windows"] for r in rows), violations=sum(r["violations"] for r in rows),
                   clean=sum(r["clean"] for r in rows), relapse=sum(r["relapse"] for r in rows),
                   never_pass=sum(r["first_pass"] is None for r in rows),
                   difference=fmean(r["difference"] for r in rows),
                   absolute=fmean(r["absolute"] for r in rows),
                   mean_peak=fmean(r["peak"] for r in rows), max_peak=max(r["peak"] for r in rows), **out)


def windows(scenario):
    start = window(scenario)
    yield "full", 0, N
    yield "first", 0, DAY
    if start:
        yield "post", start, N
        yield "first_post", start, start+DAY


def interval(groups, scenario, start, end):
    rows = [r for g in groups for r in by(g, "blocks", scenario=scenario) if start <= r["begin"] < end]
    require(len(rows)*WINDOW == len(groups)*(end-start))
    delta = {k:fmean(r[k] for r in rows) for level in LEVELS
             for k in (level+"_difference", level+"_absolute")}
    return numeric(dict(begin=start, end=end, **delta, **absolute(rows, WINDOW),
                        **absolute(rows, WINDOW, "stable_", "stable_")))


def exposure(groups):
    for s in EVENTS:
        for tag, start, end in windows(s):
            yield dict(scenario=s, window=tag, **interval(groups, s, start, end))


def blocks(groups):
    for s in EVENTS:
        for start in range(0, N, WINDOW):
            yield dict(scenario=s, **interval(groups, s, start, start+WINDOW))


def review_outcomes(rows):
    a = absolute(rows, DAY, "daily_")
    b = absolute(rows, DAY, "fixed_")
    result = {}
    for key in a:
        result["daily_"+key] = a[key]
        result["fixed_"+key] = b[key]
        result["delta_"+key] = a[key]-b[key] if rows else None
    return result


def reviews(groups):
    for scenario in PULSES:
        all_rows = [one(g, "reviews", scenario=scenario) for g in groups]
        for selected in ("all", "changed", "unchanged", *DIRECTIONS):
            rows = [r for r in all_rows if selected == "all" or selected == r["first"]
                    or selected == ("changed" if r["changed"] else "unchanged")]
            next_values = {(day, d):sum((r["next_day"], r["next_direction"]) == (day, d) for r in rows)
                           for day, d in product(range(2, 6), DIRECTIONS)}
            none = sum(r["next_day"] is None for r in rows)
            require(none+sum(next_values.values()) == len(rows))
            yield numeric(dict(scenario=scenario, selected=selected, cases=len(rows),
                               first_up=sum(r["first"] == "up" for r in rows),
                               first_down=sum(r["first"] == "down" for r in rows),
                               edits=sum(r["edits"] for r in rows), no_next=none,
                               **{f"next_{d}_{day}":n for (day,d),n in next_values.items()},
                               reversed=sum(r["changed"] and r["next_direction"] in DIRECTIONS and
                                            r["next_direction"] != r["first"] for r in rows),
                               different_end=sum(r["different_end"] for r in rows), **review_outcomes(rows)))


def describe(plan, worlds):
    result = {k:[] for k in MEASURES}
    arms = sorted({c.arm for c in worlds})
    for arm in arms:
        subset = {c:g for c,g in worlds.items() if c.arm == arm}
        for cohort, members in cohorts(plan, subset):
            base = dict(cohort=cohort, arm=arm, pairs=len(members), profiles=len({s for s,_ in members}))
            for name, fn in zip(MEASURES, (forks, reviews, factors, distances, blocks, exposure), strict=True):
                result[name].extend(dict(**base, **row) for row in fn(list(members.values())))
    require(all(result.values()))
    return result
