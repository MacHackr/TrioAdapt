"""TA-22. Reconstruct delayed quantile scores from observations alone, using cumulative counts."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from math import isfinite

from metrics import LENGTH


def require(condition, detail="Invalid TA-22 evidence"):
    if not condition:
        raise ValueError(detail)


def close(x, y, limit=1e-6):
    require(type(x) in (float, int) and type(y) in (float, int) and isfinite(x) and isfinite(y)
            and abs(x-y) <= limit, f"TA-22: different numbers {x} and {y}")


def pinball(observation, forecast, probability):
    return (observation-forecast)*probability if observation >= forecast else (forecast-observation)*(1-probability)


@dataclass
class Cell:
    steps: int
    event: bool
    issued: int = 0
    pending: int = 0
    dropped: int = 0
    crossed: int = 0
    scored: int = 0
    below: int = 0
    underMiddle: int = 0
    above: int = 0
    fixedBelow: int = 0
    fixedUnderMiddle: int = 0
    fixedAbove: int = 0
    lowerLoss: float = 0.
    middleLoss: float = 0.
    upperLoss: float = 0.
    fixedLowerLoss: float = 0.
    fixedMiddleLoss: float = 0.
    fixedUpperLoss: float = 0.
    maxAbsolute: int = 150


class Delayed:
    def __init__(self, h, adaptive):
        self.adaptive = adaptive
        self.h = h
        self.cells = [Cell(h, False), Cell(h, True)]
        self.open = deque()
        self.restart()

    def restart(self):
        # Account for the actual pending queue, independent of the reported counters.
        while self.open:
            c = self.cells[self.open.popleft()[0]]
            c.dropped += 1
            c.pending -= 1
        self.counts = [[0, 0, 0, 0], [0, 0, 0, 0]]

    def shifts(self, context):
        if not self.adaptive:
            return -150, 0, 150
        n, left, middle, right = self.counts[context]
        return n - 10*left - 150, 5*n - 10*middle, 150 - n + 10*right

    def settle(self, value):
        context, anchor, lo, center, hi = self.open.popleft()
        c = self.cells[context]
        c.pending -= 1
        c.scored += 1
        flags = (value < lo, value < center, value > hi)
        counts = self.counts[context]
        counts[0] += 1
        counts[1] += flags[0]
        counts[2] += flags[1]
        counts[3] += flags[2]
        c.below += flags[0]
        c.underMiddle += flags[1]
        c.above += flags[2]
        c.fixedBelow += value < anchor-30
        c.fixedUnderMiddle += value < anchor
        c.fixedAbove += value > anchor+30
        c.lowerLoss += pinball(value, lo, .1)
        c.middleLoss += abs(value-center)/2
        c.upperLoss += pinball(value, hi, .9)
        c.fixedLowerLoss += pinball(value, anchor-30, .1)
        c.fixedMiddleLoss += abs(value-anchor)/2
        c.fixedUpperLoss += pinball(value, anchor+30, .9)
        c.maxAbsolute = max(c.maxAbsolute, *map(abs, self.shifts(context)))
        require(c.maxAbsolute <= 1805 + 9*(self.h+1), "TA-22 delay bound")

    def predict(self, value, anchor, context):
        if len(self.open) == self.h:
            self.settle(value)
        lo, median, hi = self.shifts(context)
        nearest = (anchor+lo/5, anchor+median/5, anchor+hi/5)
        self.open.append((context, anchor, *nearest))
        c = self.cells[context]
        c.issued += 1
        c.pending += 1
        c.crossed += not (nearest[0] <= nearest[1] <= nearest[2])
        return (*nearest, self.counts[context][0])


class Audit:
    """Duplicate counter persists across a rejected CGM, but not a changed profile."""
    def __init__(self, arm):
        require(arm in ("onlineBand", "staticBand"))
        self.lags = [Delayed(h, arm == "onlineBand") for h in (12, 30)]
        self.total = self.valid = self.rejected = self.warming = self.segments = 0
        self.previous = None
        self.run = self.repeat = 0
        self.level = self.speed = 0.
        self.last_event = -100

    def cut(self):
        if self.run >= 3:
            for d in self.lags:
                d.restart()
        self.run = 0
        self.last_event = -100

    def feed(self, value, event=False, restart=False):
        require(self.total < LENGTH and (value is None or type(value) is int)
                and type(event) is bool and type(restart) is bool)
        if restart:
            self.cut()
            self.previous = None
            self.repeat = 0
        self.total += 1
        self.repeat = self.repeat+1 if value is not None and value == self.previous else 0
        jump = self.previous is not None and value is not None and abs(value-self.previous) > 44
        self.previous = value
        if value is None or not 39 <= value <= 400 or self.repeat >= 8 or jump:
            self.cut()
            self.rejected += 1
            return None
        if event:
            self.last_event = self.total
        if self.run == 0:
            self.level, self.speed = float(value), 0.
        else:
            estimate = self.level+self.speed
            residual = min(18., max(-18., value-estimate))
            self.level = estimate + .55*residual
            self.speed = min(8., max(-8., .84*self.speed + .13*residual))
        self.run += 1
        if self.run < 3:
            self.warming += 1
            return None
        self.valid += 1
        self.segments += self.run == 3
        anchor = min(400., max(39., self.level + 4*self.speed))
        context = int(self.total-self.last_event < 24)
        return tuple(d.predict(value, anchor, context) for d in self.lags)

    def report(self):
        cells = [vars(c).copy() for d in self.lags for c in d.cells]
        for c in cells:
            require(0 <= c["pending"] <= c["steps"] and
                    c["scored"]+c["pending"]+c["dropped"] == c["issued"])
        require(self.rejected+self.valid+self.warming == self.total and
                sum(c["issued"] for c in cells) == 2*self.valid)
        return dict(total=self.total, valid=self.valid, rejected=self.rejected, warming=self.warming,
                    segments=self.segments, cells=cells)


def compare(expected, actual):
    """No tolerance for counts, flags, key lists or ordering. Sum tolerance only for losses."""
    if isinstance(expected, dict):
        require(type(actual) is dict and expected.keys() == actual.keys(), "TA-22: different record fields")
        for key in expected:
            if key.endswith("Loss"):
                close(expected[key], actual[key])
            else:
                compare(expected[key], actual[key])
    elif isinstance(expected, list):
        require(type(actual) is list)
        for a, b in zip(expected, actual, strict=True):
            compare(a, b)
    else:
        require(type(expected) is type(actual) and expected == actual, f"TA-22: {expected!r} != {actual!r}")
