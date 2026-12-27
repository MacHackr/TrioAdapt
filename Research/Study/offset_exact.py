"""All 256 draws of four independent profiles. Both initial conditions always travel together."""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

from campaign import OFFSETS
from inference import MAIN_ZONES, exact, grouped

PEOPLE = tuple(range(401, 405))


def quantile(ordered, probability):
    if not ordered or not 0 <= probability <= 1:
        raise ValueError("Invalid percentile")
    where = (len(ordered)-1)*Fraction(probability)
    lower = int(where)
    part = where - lower
    if not part:
        return ordered[lower]
    return (1-part)*ordered[lower] + part*ordered[lower+1]


def draw(plan, pairs, measure):
    if plan not in OFFSETS or measure not in (*MAIN_ZONES, "edits"):
        raise ValueError("Unknown offset contrast")
    by_subject = defaultdict(list)
    wanted = Counter(product(PEOPLE, OFFSETS[plan]))
    if wanted != Counter((p.subject, p.seed) for p in pairs):
        raise ValueError("Four complete profiles required, with each planned condition exactly once")
    for p in pairs:
        x = Fraction(exact(p.left, measure))
        y = Fraction(exact(p.right, measure))
        by_subject[p.subject].append(x-y)
    means = [sum(by_subject[k])/len(OFFSETS[plan]) for k in PEOPLE]
    all_draws = sorted(sum(values)/4 for values in product(means, repeat=4))
    avg = sum(means)/4
    if sum(all_draws)/256 != avg:
        raise ValueError("Resampling changed the empirical mean")
    return avg, quantile(all_draws, Fraction(1, 40)), quantile(all_draws, Fraction(39, 40))


def within(metric, value):
    if metric == "tir":
        return value >= 0
    return value < 0 if metric == "edits" else value <= 0


def gates(plan, data, a, b, earlier):
    cells = grouped(plan, data, a, b)
    rows = []
    for r in earlier["checks"]:
        case = (r["scenario"], r["policy"], "nominal")
        name = r["metric"]
        avg, lo, hi = draw(plan, cells[case], name)
        limit = lo if name == "tir" else hi
        if float(avg) != r["difference"] or within(name, avg) != r["point_pass"]:
            raise ValueError("Full enumeration disagrees with prespecified decision")
        rows.append(dict(scenario=case[0], policy=case[1], metric=name, profile_draws=256,
                         avg_exact=str(avg), lo_exact=str(lo), hi_exact=str(hi), lo=float(lo), hi=float(hi),
                         point_pass=within(name, avg), interval_pass=within(name, limit)))
    expected = {(s, p, k) for s in ("up", "down") for p in ("fixed", "standard")
                for k in (*MAIN_ZONES, *(("edits",) if p == "standard" else ()))}
    if {(r["scenario"], r["policy"], r["metric"]) for r in rows} != expected or len(rows) != len(expected):
        raise ValueError("Complete original conditions are required")
    return rows
