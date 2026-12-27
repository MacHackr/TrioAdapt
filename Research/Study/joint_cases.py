"""TA-15. Count simultaneous outcomes using exact five-minute counts in paired virtual worlds."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from inference import INTERVALS, MAIN_ZONES, count_at
from metrics import Case, DAY, SCENARIOS

POLICIES = ("fixed", "standard")
ZONES = tuple(f"{p}_{z}" for p in POLICIES for z in MAIN_ZONES)
PLASMA = tuple(f"{p}_plasma_{z}" for p in POLICIES for z in MAIN_ZONES)
RESCUES = tuple(p + "_rescues" for p in POLICIES)
DAYS = tuple(f"{p}_d{d}_{z}" for p in POLICIES for d in range(1, 7) for z in MAIN_ZONES)
NAMES = ZONES + PLASMA + RESCUES + DAYS
KINDS = ("fewer_met", "fewer_missed", "both_zero", "same_positive", "more")
BOTH = (("sustained", "up", "down"), ("pulse", "pulseUp", "pulseDown"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def signal(row, scenario):
    """Fixed profile only. No credit for re-entry after an unobserved response."""
    require(scenario in SCENARIOS, "Unexpected scenario")
    if scenario == "stable":
        require(row["false_shift"] in (0, 1), "Stable control missing")
        return int(not row["false_shift"])
    require(row["hit24"] in (0, 1), "Missing initial response flag")
    hit = int(row["hit24"])
    if scenario.startswith("pulse"):
        return int(hit and row["return_h"] is not None and row["return_h"] <= 24)
    return hit


def minutes(row, prefix, n):
    return tuple(5 * count_at(row[prefix + z], n) for z in MAIN_ZONES)


def values(rows):
    require(len(rows) == 2 and rows[0]["edits"] == 0, "One fixed and one reviewed trajectory required")
    zones, plasma, rescues, days = [], [], [], []
    for row in rows:
        require(row["coverage"] == row["plasma_coverage"] == 100, "Incomplete measurements")
        observed = minutes(row, "", INTERVALS)
        by_day = [minutes(row, f"d{i}_", DAY) for i in range(1, 7)]
        require(tuple(map(sum, zip(*by_day, strict=True))) == observed, "Daily glucose totals disagree")
        zones.extend(observed)
        plasma.extend(minutes(row, "plasma_", INTERVALS))
        rescues.append(int(row["rescues"]))
        days.extend(value for day in by_day for value in day)
    return tuple(zones + plasma + rescues + days)


def passes(labels, differences, sign=1):
    return all((d * sign >= 0 if label.endswith("_tir") else d * sign <= 0)
               for label, d in zip(labels, differences, strict=True))


@dataclass(frozen=True)
class Result:
    """Summed differences over equal-weight, complete cases. No floating-point sign tests."""
    count: int
    left: int
    right: int
    left_signal: int
    right_signal: int
    delta: tuple[int, ...]

    def __post_init__(self):
        require(type(self.count) is int and self.count > 0, "Missing comparison cases")
        require(all(type(v) is int and 0 <= v <= 3*self.count for v in (self.left, self.right)),
                "Inconsistent review count")
        require(all(type(v) is int and 0 <= v <= self.count for v in (self.left_signal, self.right_signal)),
                "Inconsistent timing count")
        require(len(self.delta) == len(NAMES) and all(type(v) is int for v in self.delta), "Incomplete vector")

    @property
    def cgm(self):
        return passes(ZONES, self.delta[:len(ZONES)])

    @property
    def goal(self):
        return self.left < self.right and self.cgm

    @property
    def reverse(self):
        return self.right < self.left and passes(ZONES, self.delta[:len(ZONES)], -1)

    @property
    def guarded(self):
        return self.goal and passes(PLASMA + RESCUES, self.delta[len(ZONES):-len(DAYS)])

    @property
    def daily(self):
        return self.guarded and passes(DAYS, self.delta[-len(DAYS):])

    @property
    def kind(self):
        if self.left < self.right:
            return "fewer_met" if self.cgm else "fewer_missed"
        if self.left > self.right:
            return "more"
        return "same_positive" if self.left else "both_zero"

    def report(self, daily=False):
        names = NAMES if daily else NAMES[:-len(DAYS)]
        return dict(n=self.count, edits=self.left, reference_edits=self.right,
                    change=self.left - self.right, category=self.kind,
                    six=int(self.cgm), goal=int(self.goal), reverse=int(self.reverse),
                    guarded=int(self.guarded), daily=int(self.daily),
                    signal=self.left_signal, reference_signal=self.right_signal,
                    **dict(zip(names, self.delta[:len(names)], strict=True)))


@dataclass(frozen=True)
class Observation:
    subject: int
    seed: int
    scenario: str
    stimuli: str
    result: Result

    @property
    def unit(self):
        return self.subject, self.seed


def measure(data, left, right, subject, seed, scenario):
    require(scenario in SCENARIOS and left != right, "Unsupported paired comparison")
    trials = [[data[Case(arm, subject, seed, scenario, p)] for p in POLICIES] for arm in (left, right)]
    inputs = {x["stimuli"] for pair in trials for x in pair}
    require(len(inputs) == 1, "Different external histories")
    x, y = trials
    diff = tuple(a-b for a, b in zip(values(x), values(y), strict=True))
    result = Result(1, int(x[1]["edits"]), int(y[1]["edits"]), signal(x[0], scenario),
                    signal(y[0], scenario), diff)
    return Observation(subject, seed, scenario, inputs.pop(), result)


def average(items: Iterable[Result]) -> Result:
    """All decisions compare sums. Divide by the emitted n only for reported means."""
    rows = list(items)
    require(rows, "No cases")
    return Result(sum(r.count for r in rows), sum(r.left for r in rows), sum(r.right for r in rows),
                  sum(r.left_signal for r in rows), sum(r.right_signal for r in rows),
                  tuple(map(sum, zip(*(r.delta for r in rows), strict=True))))
