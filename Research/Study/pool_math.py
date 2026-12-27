"""TA-21 independent audit using scalar probability recursions and minimum-cost paths."""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, fsum, inf, isfinite, log

from metrics import HOUR, LENGTH

RATES = (0., 1/96, 1/24, 1/6)
N = 5
FLAT = (1/N,)*N
LOWER, UPPER = 1/1.45, 1/0.65
INITIAL = (1-LOWER)/(UPPER-LOWER)
EXPERTS = ("frozen", "balance", "bayes", "matched", "daily")
ABS = 1e-10
TOTAL = 1e-8


def require(condition, detail="Invalid TA-21 evidence"):
    if not condition:
        raise ValueError(detail)


def close(x, y, tolerance=ABS):
    require(isfinite(x) and isfinite(y) and abs(x-y) <= tolerance, f"Unequal values {x!r}, {y!r}")


def unit(x):
    return type(x) in (float, int) and 0 <= x <= 1


def mixture(xs, weights):
    require(len(xs) == N == len(weights) and all(map(unit, xs)) and all(map(unit, weights)))
    close(fsum(weights), 1)
    # Reconstruct the two logarithmic scores on the unit interval separately.
    def endpoint(y):
        return -log(fsum(p*exp(-2*(x-y)**2) for x, p in zip(xs, weights, strict=True)))/2
    prediction = (1 + endpoint(0)-endpoint(1))/2
    require(min(xs)-ABS <= prediction <= max(xs)+ABS)
    return max(0., min(1., prediction))


def label(basal, meal, activity, change, sensitivity):
    require(all(type(v) in (int, float) and isfinite(v) for v in (basal, meal, activity, change, sensitivity)))
    require(basal > 0 and sensitivity > 0 and meal >= 0 and activity >= 0)
    if not activity:
        return 0.5, 0.
    scaled = ((basal + meal - change/sensitivity)/activity - LOWER)/(UPPER-LOWER)
    require(isfinite(scaled) and isfinite(basal+meal))
    return max(0., min(1., scaled)), min(activity, basal)/(basal+meal)


def penalized(previous, loss, rate):
    """Minimum negative log-path plus realized losses, including a possible self-redraw."""
    stay = -log(1-rate+rate/N)/2
    switch = -log(rate/N)/2 if rate else inf
    if previous is None:
        return [v + log(N*len(RATES))/2 for v in loss]
    any_switch = min(previous) + switch
    # The origin achieving any_switch may be i itself, but in that case staying is cheaper.
    return [v + min(p+stay, any_switch) for v, p in zip(loss, previous, strict=True)]


@dataclass(frozen=True)
class Step:
    forecast: float
    equal: float
    loss: float
    flat_loss: float
    bound: float
    best_path: float | None
    distribution: tuple[float, ...]


class Audit:
    """One bounded interval of continuous support, completely reset between segments."""
    def __init__(self, arm):
        require(arm in ("pool", "equal"))
        self.active = arm == "pool"
        self.masses = [tuple(p/len(RATES) for p in FLAT) for _ in RATES]
        self.path = [None]*len(RATES)
        self.loss = self.bill = self.flat = 0.
        self.count = 0
        self.individual = [0.]*N

    @property
    def weights(self):
        return tuple(fsum(column) for column in zip(*self.masses, strict=True))

    def observe(self, inputs, y, weight):
        require(unit(y) and unit(weight) and self.count < LENGTH//HOUR)
        distribution = self.weights
        forecast = mixture(inputs, distribution)
        uniform = mixture(inputs, FLAT)
        loss = weight * (forecast-y)**2
        flat_loss = weight * (uniform-y)**2
        losses = tuple(weight*(x-y)**2 for x in inputs)
        factors = tuple(exp(-2*v) for v in losses)
        rows = [tuple(p*e for p, e in zip(row, factors, strict=True)) for row in self.masses]
        z = fsum(fsum(row) for row in rows)
        bound = -log(z)/2
        require(loss <= bound+ABS, "One-step logarithmic inequality failed")
        self.individual = [a+b for a, b in zip(self.individual, losses, strict=True)]
        self.count += 1
        self.loss += loss
        self.bill += bound
        self.flat += flat_loss
        require(self.loss <= self.bill+TOTAL, "Cumulative aggregation inequality failed")
        best = None
        if self.active:
            for j, rate in enumerate(RATES):
                # Full five-by-five transition matrix applied to each unnormalized posterior.
                self.masses[j] = tuple(
                    fsum(value*((1-rate)*(i == k) + rate/N) for i, value in enumerate(rows[j]))/z for k in range(N)
                )
                self.path[j] = penalized(self.path[j], losses, rate)
            best = min(min(row) for row in self.path)
            require(self.bill <= best+TOTAL, "Switching-path bound failed")
            require(best <= min(self.individual)+log(N*len(RATES))/2+TOTAL, "Static path lost")
        else:
            close(loss, flat_loss)
        return Step(forecast, uniform, loss, flat_loss, bound, best, distribution)


def schedule(rows):
    """Recover every accepted interval from scale changes and the raw synthetic sensor."""
    require(len(rows) == LENGTH, "Incomplete sensor record")
    previous = None
    same = valid = count = 0
    segment = -1
    active = False
    level = speed = change = 0.
    lowest = inf
    last_scale = None
    for step, row in enumerate(rows):
        value = row["cgm"]
        scale = row["scale"]
        if scale != last_scale:
            previous = None
            same = valid = count = 0
            active = False
            last_scale = scale
        same = same+1 if value is not None and value == previous else 0
        spike = previous is not None and abs((value if value is not None else previous)-previous) > 44
        previous = value
        if value is None or not 39 <= value <= 400 or spike or same >= 8:
            count = valid = 0
            speed = 0.
            active = False
            continue
        start = level
        if not valid:
            level, speed = float(value), 0.
        else:
            expected = level+speed
            error = max(-18., min(18., value-expected))
            level = expected + 0.55*error
            speed = max(-8., min(8., 0.84*speed+0.13*error))
        valid += 1
        if valid < 3:
            continue
        if not active:
            segment += 1
            active = True
            count, block, change, lowest = 0, 0, 0., inf
            continue
        count += 1
        change += level-start+(start-135)*(1-exp(-5/230))
        lowest = min(lowest, level)
        if count == HOUR:
            yield step, segment, block, change, lowest
            block += 1
            count, change, lowest = 0, 0., inf
