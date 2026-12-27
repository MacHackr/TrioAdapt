"""Paired clocks from verified, dimensionless fixed-profile summaries (TA-17)."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from math import gcd
from statistics import median

from actuation_measure import COMPONENTS, FIELDS, FOLDER, PERIOD, record
from fork_runner import table
from metrics import DAY
from paired_evidence import evidence, read
from paired_tables import by, one
from paired_time import DIRECTIONS, EVENTS, PULSES
from prefix_controls import signature
from prefix_series import encode


@dataclass(frozen=True)
class Difference:
    rate: int
    micro: int
    meal: int
    denominator: int

    def __post_init__(self):
        values = (self.rate, self.micro, self.meal)
        if (any(type(x) is not int for x in (*values, self.denominator))
                or self.denominator <= 0 or gcd(*values, self.denominator) != 1
                or sum(min(0, v) for v in values) < -self.denominator):
            raise ValueError("Noncanonical or physically impossible signed differences")

    @property
    def numerator(self):
        return self.rate+self.micro+self.meal

    def ratios(self):
        return {name: Fraction(100*value, self.denominator) for name, value in zip(
            ("total", *COMPONENTS), (self.numerator, self.rate, self.micro, self.meal), strict=True)}

    def directional(self, s):
        if s not in EVENTS:
            raise ValueError("Expected a step or pulse")
        return self.numerator if s in ("up", "pulseUp") else -self.numerator

    def met(self, s):
        return 8*self.directional(s) >= self.denominator

    def close(self):
        return 10*abs(self.numerator) <= self.denominator


def decode(c, rows):
    days = {}
    if len(rows) != len(EVENTS)*PERIOD:
        raise ValueError("Wrong number of associated days")
    for row, (s, day) in zip(rows, product(EVENTS, range(1, PERIOD+1)), strict=True):
        expected = dict(arm=c.arm, subject=c.subject, seed=c.seed, scenario=s, day=day)
        if tuple(row) != FIELDS or any(row[k] != x for k, x in expected.items()):
            raise ValueError("Unexpected case, clock, event, or column")
        days.setdefault(s, []).append(Difference(*(row[key] for key in (*COMPONENTS, "denominator"))))
    for step, pulse in zip(DIRECTIONS, PULSES, strict=True):
        if days[step][0] != days[pulse][0]:
            raise ValueError("Day one differs between pulse and sustained change")
    return days


def inspect(plan, stage, folder=FOLDER):
    groups, receipt = evidence(plan, stage)
    base = folder/(plan+"-"+stage)
    content = base.with_suffix(".csv").read_bytes()
    source = base.with_suffix(".json")
    if source.read_bytes() != encode(record(plan, stage, receipt, len(groups), content)):
        raise ValueError("Missing or modified paired-receipt manifest")
    rows = read(base.with_suffix(".csv"))
    n = len(EVENTS)*PERIOD
    if len(rows) != len(groups)*n or table(rows, FIELDS) != content:
        raise ValueError("Wrong number or encoding of cases")
    records = {c: (decode(c, rows[i*n:(i+1)*n]), group) for i, (c, group) in enumerate(groups.items())}
    return records, signature(source)


def series(flags):
    if not flags or not all(type(v) is bool for v in flags):
        raise ValueError("A complete, nonempty sequence of observed calendar days is required")
    met = [i for i, flag in enumerate(flags, 1) if flag]
    missed = [i for i, flag in enumerate(flags, 1) if not flag]
    first = met[0] if met else None
    permanent = None if not flags[-1] else 1+max(missed, default=0)
    return dict(first=first, permanent=permanent, unresolved=int(permanent is None),
                relapse=int(first is not None and any(i > first for i in missed)),
                by1=int(permanent == 1), by2=int(permanent is not None and permanent <= 2),
                by3=int(permanent is not None and permanent <= 3))


def indicator(x):
    return int(x is not None and x <= DAY)


def clocks(s, days, group):
    if s not in EVENTS or len(days) != PERIOD:
        raise ValueError("Expected six full days and a known event")
    pulse = s in PULSES
    flags = [d.close() for d in days[1:]] if pulse else [d.met(s) for d in days]
    factors = one(group, "factors", scenario=s)
    distances = one(group, "distances", scenario=s, level="cgm", limit=10)
    if distances["begin"] != (DAY if pulse else 0):
        raise ValueError("Mismatched sensor baseline")
    when = factors["twin_return" if pulse else "twin_response"]
    return dict(initial_factor=indicator(factors["twin_response"]), initial_amount=int(days[0].met(s)),
                factor=indicator(when), amount=int(flags[0]), cgm=distances["by24"],
                **series(flags))


def axis(s):
    if s not in EVENTS:
        raise ValueError("Unexpected episode")
    return "return" if s in PULSES else "change"


def day_row(s, t, d, group):
    """Signed percentages use the same control-day denominator. No direction reversal here."""
    if not 1 <= t <= PERIOD:
        raise ValueError("Only complete post-event days")
    post = s in PULSES and t > 1
    blocks = [r for r in by(group, "blocks", scenario=s) if (t-1)*DAY <= r["begin"] < t*DAY]
    if len(blocks) != 4 or sum(r["end"]-r["begin"] for r in blocks) != DAY:
        raise ValueError("Incomplete paired sensor day")
    zones = {k: sum(r[k] for r in blocks) for k in (
        "cgm_inside", "cgm_below70", "cgm_below54", "rescues",
        "stable_cgm_inside", "stable_cgm_below70", "stable_cgm_below54", "stable_rescues")}
    ratios = d.ratios()
    if sum(ratios[k] for k in COMPONENTS) != ratios["total"]:
        raise ValueError("Component accounting mismatch")
    return dict(**ratios, met=int(d.close() if post else d.met(s)),
                opposite=None if post else int(d.directional(s) < 0),
                cancellation=int(min(d.rate, d.micro, d.meal) < 0 < max(d.rate, d.micro, d.meal)),
                **zones)


def summarize(rows, pulse):
    if not rows:
        raise ValueError("Cannot summarize an empty cohort")
    output = dict(n=len(rows))
    for name in ("initial_factor", "initial_amount", "factor", "amount", "cgm", "unresolved", "relapse",
                 "by1", "by2", "by3"):
        output[name] = sum(r[name] for r in rows)
    for name in ("first", "permanent"):
        observed = [r[name] for r in rows if r[name] is not None]
        output[name+"_n"] = len(observed)
        output[name+"_median_complete"] = float(median(observed)) if observed else None
    for a, b in product((0, 1), repeat=2):
        output[f"initial_f{a}a{b}"] = sum((r["initial_factor"], r["initial_amount"]) == (a,b) for r in rows)
        for c in (0, 1):
            output[f"f{a}a{b}g{c}"] = sum((r["factor"], r["amount"], r["cgm"]) == (a,b,c) for r in rows)
    subset = [r for r in rows if r["initial_amount"]]
    for name in ("amount", "unresolved", "relapse"):
        output["after_hit_"+name] = sum(r[name] for r in subset) if pulse else None
    return output


def average(rows, key):
    values = [r[key] for r in rows]
    if all(x is None for x in values):
        return None
    if any(x is None for x in values):
        raise ValueError("Partial group")
    return sum(map(Fraction, values))/len(values)


def daily(rows):
    out = dict(n=len(rows))
    for key in ("total", *COMPONENTS):
        out[key+"_pct"] = float(average(rows, key))
    for k in ("met", "opposite", "cancellation", "cgm_inside", "cgm_below70", "cgm_below54", "rescues",
              "stable_cgm_inside", "stable_cgm_below70", "stable_cgm_below54", "stable_rescues"):
        out[k] = None if rows[0][k] is None else sum(r[k] for r in rows)
    return out


def difference(first, second, keys):
    if not first or first.keys() != second.keys():
        raise ValueError("Unpaired cases")
    out = {}
    for key in keys:
        left = [r[key] for r in first.values()]
        right = [second[p][key] for p in first]
        if all(v is None for v in (*left, *right)):
            out[key] = None
        elif any(v is None for v in (*left, *right)):
            raise ValueError("Partially paired observation")
        else:
            deltas = [a-b for a, b in zip(left, right, strict=True)]
            scale = 1 if key in ("total", *COMPONENTS) else 100
            out[key] = float(scale*sum(map(Fraction, deltas))/len(deltas))
    return out
