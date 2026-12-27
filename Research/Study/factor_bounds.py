"""TA-16. Necessary, never sufficient, conditions for a pre-event-relative factor signal."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite

from metrics import Case, HOUR, WINDOW

LEARNING = ("adapt", "combined", "memory", "regime", "regimeMemory")
UP = ("up", "pulseUp", "briefUp", "rampUp", "reverse", "mildUp", "strongUp")
DOWN = ("down", "pulseDown", "briefDown", "rampDown", "mildDown", "strongDown")
HORIZONS = {"briefUp": 6, "briefDown": 6, "pulseUp": 24, "pulseDown": 24, "reverse": 72}
LIMITS = {"trio": (0.70, 1.20), **dict.fromkeys(LEARNING, (0.65, 1.45))}


@dataclass(frozen=True)
class Bound:
    ceiling: bool
    limit: float
    target: float
    ratio: float
    accessible: bool

    @classmethod
    def measure(cls, method, event, prior):
        if method not in LIMITS or event not in UP + DOWN:
            raise ValueError(f"{method}/{event}: no registered response bound")
        low, high = LIMITS[method]
        if not isfinite(prior) or not low <= prior <= high:
            raise ValueError(f"{method}: pre-event median outside the allowed scale")
        half = 0.06 if event.startswith("mild") else 0.20 if event.startswith("strong") else 0.125
        ceiling = event in UP
        limit = high if ceiling else low
        target = 1 + half if ceiling else 1 - half
        # Same binary division and inclusivity as the original clock. Do not cross multiply.
        ratio = limit / prior
        return cls(ceiling, limit, target, ratio, ratio >= target if ceiling else ratio <= target)


@dataclass(frozen=True)
class Observation:
    case: Case
    stimuli: str
    prior: float
    bound: Bound
    event_hours: int
    tick: int | None

    @classmethod
    def measure(cls, case, row):
        event = case.scenario
        bound = Bound.measure(case.arm, event, row["pre_factor"])
        lower, upper = LIMITS[case.arm]
        if not lower <= row["last_factor"] <= upper:
            raise ValueError(f"{case.key}: terminal median outside the allowed scale")
        horizon = HORIZONS.get(event, 144)
        time = row["response_h"]
        tick = None
        if time is not None:
            if not bound.accessible:
                raise ValueError(f"{case.key}: response outside the reachable interval")
            if not isfinite(time) or not WINDOW / HOUR <= time <= horizon:
                raise ValueError(f"{case.key}: impossible event time")
            tick = round(time * HOUR)
            if tick / HOUR != time:
                raise ValueError(f"{case.key}: event time not on the original clock")
        for period in (24, 48, 72, 144):
            if row[f"hit{period}"] != int(tick is not None and tick <= period * HOUR):
                raise ValueError(f"{case.key}: conflicting cumulative indicator")
        return cls(case, row["stimuli"], row["pre_factor"], bound, horizon, tick)

    def hit(self, hours):
        if hours not in (min(24, self.event_hours), self.event_hours):
            raise ValueError("Invalid reporting horizon")
        return self.tick is not None and self.tick <= hours * HOUR

    def record(self):
        return {**vars(self.case), "stimuli": self.stimuli, "prior": self.prior,
                "side": "high" if self.bound.ceiling else "low",
                "limit": self.bound.limit, "target_ratio": self.bound.target,
                "extreme_ratio": self.bound.ratio, "accessible": int(self.bound.accessible),
                "event_hours": self.event_hours, "response_tick": self.tick,
                "by24": int(self.hit(min(24, self.event_hours))),
                "by_end": int(self.hit(self.event_hours))}


def summarize(items, hours):
    if not items:
        raise ValueError("Empty signal group")
    accessible = sum(x.bound.accessible for x in items)
    hits = sum(x.hit(hours) for x in items)
    later = sum(x.tick is not None and not x.hit(hours) for x in items)
    missing = accessible - hits - later
    if missing < 0:
        raise ValueError("Inconsistent event counts")
    return dict(n=len(items), profiles=len({x.case.subject for x in items}),
                excluded=len(items)-accessible, accessible=accessible,
                hits=hits, later=later, open_without_hit=missing)


def contrast(pairs, hours):
    if not pairs:
        raise ValueError("No matching population")
    both = left = right = neither = 0
    hits_a = hits_b = open_a = open_b = other_a = other_b = 0
    for a, b in pairs:
        if (a.case.arm not in LEARNING or b.case.arm != "trio" or a.case.arguments[1:] != b.case.arguments[1:]
                or a.stimuli != b.stimuli or a.event_hours != b.event_hours):
            raise ValueError("Different case, stimuli, controller or event horizon")
        x, y = a.bound.accessible, b.bound.accessible
        is_a, is_b = a.hit(hours), b.hit(hours)
        if (is_a and not x) or (is_b and not y):
            raise ValueError("A blocked threshold cannot have a hit")
        hits_a += is_a
        hits_b += is_b
        if x and y:
            both += 1
            open_a += is_a
            open_b += is_b
        else:
            left += x
            right += y
            neither += not x and not y
            other_a += is_a
            other_b += is_b
    n = len(pairs)
    overall = hits_a - hits_b
    common = open_a - open_b
    other = other_a - other_b
    if (both + left + right + neither != n or open_a + other_a != hits_a or
            open_b + other_b != hits_b or common + other != overall):
        raise ValueError("The exact count identity failed")
    return dict(n=n, profiles=len({a.case.subject for a, _ in pairs}),
                both=both, method_only=left, trio_only=right, neither=neither,
                hits_method=hits_a, hits_trio=hits_b, common_hits_method=open_a, common_hits_trio=open_b,
                difference=overall, common_part=common, other_part=other,
                difference_pp=100 * overall / n, common_part_pp=100 * common / n, other_part_pp=100 * other / n,
                conditional_method_pct=100 * open_a / both if both else None,
                conditional_trio_pct=100 * open_b / both if both else None)
