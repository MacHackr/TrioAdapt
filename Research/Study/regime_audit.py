"""Independent TA-10 reconstruction from chronological synthetic measurements and virtual receipts."""
from __future__ import annotations

from dataclasses import dataclass
from math import copysign, exp, floor, isclose, isfinite, log, log1p, pi, sin, sqrt
from statistics import fmean

from metrics import DAY, LENGTH, parse

SUBJECTS = (1, 2, 901, 902, 903, 904)
SHAPES = ("stable", "sustained", "pulse", "reversal", "gradual", "separated", "oscillation", "second")
SOURCES = ("ablation", "adapt", "combined", "memory")
NOISE = ("ordinary", "partialReports", "drift", "pressure", "scattered", "periodic")
HOUR = 12
STEPS = tuple(range(HOUR, LENGTH, HOUR))
FIELDS = ("coverage", "mean", "min", "max", "first", "last", "slope", "sd", "half_change", "variation",
          "below_85", "announced", "rescue", "delivered", "rate", "meal_residual", "expected", "insulin",
          "carbs", "delayed_ratio", "pending_insulin", "pending_carbs", "balance", "innovation", "rise")
MASK = (1 << 64) - 1
QUANTA = 10000


class Stream:
    def __init__(self, x):
        self.x = x & MASK

    def draw(self, start, end):
        self.x = (self.x + 0x9E3779B97F4A7C15) & MASK
        y = ((self.x ^ (self.x >> 30)) * 0xBF58476D1CE4E5B9) & MASK
        y = ((y ^ (y >> 27)) * 0x94D049BB133111EB) & MASK
        return start + ((y ^ (y >> 31)) % (end + 1 - start))

    def signed(self, start, end):
        return (1 - 2 * self.draw(0, 1)) * self.draw(start, end)


def nonce(subject, seed):
    return seed ^ (subject * 0x589965CC75374CC3) ^ 0x1C69B3F74AC4AE35


def design(subject, seed):
    if subject not in SUBJECTS or not 9992 <= seed <= 10703:
        raise ValueError("Outside TA-10 development profiles or seeds")
    idx = SUBJECTS.index(subject)
    run = seed - (10000 if seed >= 10000 else 9992)
    source = idx % 4 if seed < 10000 else (run // 8) % 4
    noise = (idx + run // 32 + run % 8 + source) % 6
    r = Stream(nonce(subject, seed))
    return dict(subject=subject, seed=seed, shape=SHAPES[run % 8], history=SOURCES[source], signal=NOISE[noise],
                phase=r.draw(0, 287), onset=r.draw(240, 900), duration=r.draw(60, 432), duration2=r.draw(72, 360),
                separation=r.draw(96, 288), ramp=r.draw(72, 648), change=r.signed(100, 370), secondary=r.signed(100, 370),
                profileOffset=r.draw(-140, 140), digestion=r.draw(850, 1170), sensorStart=r.draw(288, 1440),
                sensorLength=r.draw(288, 576), sensorBias=r.signed(15, 30), gapOffset=r.draw(0, 11))


def hidden(d, step):
    age = step - d["onset"]
    first, second = d["change"] / 1000, d["secondary"] / 1000
    kind = d["shape"]
    if age < 0 or kind == "stable":
        return 0.
    if kind == "sustained":
        return first
    if kind == "pulse":
        return first if age < d["duration"] else 0.
    if kind == "reversal":
        return first if age < DAY + d["duration"] else -first
    if kind == "gradual":
        return first * min(1., age / d["ramp"])
    if kind == "separated":
        second_time = d["duration"] + d["separation"]
        if age < d["duration"]:
            return first
        return second if 0 <= age - second_time < d["duration2"] else 0.
    if kind == "oscillation":
        return first * sin(2 * pi * (age % DAY) / DAY)
    if kind == "second":
        return first if age < DAY + d["duration"] else second
    raise ValueError("Unknown trajectory")


def validate_tape(d, rows):
    profile = d["profileOffset"] / 1000
    absorption = d["digestion"] / 1000 if d["subject"] <= 2 else 1.
    gaps = Stream(nonce(d["subject"], d["seed"]) ^ 0x14341CADE2BB8AB7)
    for i, row in enumerate(rows):
        if row["review"] != "none" or not isclose(log(row["scale"]), profile, abs_tol=1e-12):
            raise ValueError(f"{i}: unexpected profile edit")
        missed = ((d["signal"] == "scattered" and gaps.draw(1, 100) <= 9) or
                  (d["signal"] == "periodic" and (i + d["gapOffset"]) % HOUR < 2))
        if (row["cgm"] is None) != missed:
            raise ValueError(f"{i}: inconsistent gap")
        if (not isclose(log(row["peripheral"]), hidden(d, i), abs_tol=1e-12) or
                row["peripheral"] != row["hepatic"] or row["absorption"] != absorption):
            raise ValueError(f"{i}: hidden assignment mismatch")


def sequential(values):
    """Match the controller's accumulation order instead of Python 3.12's compensated built-in sum."""
    value = 0.
    for term in values:
        value += term
    return value


def quantize(value, multiplier=QUANTA):
    return int(copysign(floor(abs(value) * multiplier + 0.5), value))


@dataclass
class Cascade:
    delay: int
    compartments: int
    baseline: float = 0.

    def __post_init__(self):
        self.k = 1 - exp(-5 / self.delay)
        self.stock = [self.baseline * (self.compartments * (1 - self.k) / self.k) / self.compartments
                      for _ in range(self.compartments)]

    def advance(self, value):
        for i in range(len(self.stock)):
            self.stock[i] += value
            value = self.stock[i] * self.k
            self.stock[i] -= value
        return value


def readings(rows):
    last, repeated = rows[0]["cgm"], 0
    for row in rows[1:]:
        g = row["cgm"]
        repeated = repeated + 1 if g is not None and g == last else 0
        spike = g is not None and last is not None and abs(g - last) > 44
        last = g
        yield None if spike or repeated >= 8 else g


def glucose(values):
    pairs = [(i, n) for i, n in enumerate(values) if n is not None]
    n = len(pairs)
    low = min((v for _, v in pairs), default=-1)
    if n < 8 or pairs[0][0] >= 6 or pairs[-1][0] < 6:
        return n, low, [], None
    mean = fmean(v for _, v in pairs)
    center = fmean(i for i, _ in pairs)
    gradient = sequential((i - center) * (v - mean) for i, v in pairs)
    slope = HOUR * gradient / sequential((i - center) * (i - center) for i, _ in pairs)
    sd = sqrt(sequential((v - mean) ** 2 for _, v in pairs) / n)
    increments = [abs(b - a) for a, b in zip(values, values[1:]) if a is not None and b is not None]
    change = fmean(v for i, v in pairs if i >= 6) - fmean(v for i, v in pairs if i < 6)
    return n, low, [n / HOUR, (mean - 120) / 50, (low - 120) / 50, (max(v for _, v in pairs) - 120) / 50,
                    (pairs[0][1] - 120) / 50, (pairs[-1][1] - 120) / 50, slope / 50, sd / 20, change / 50,
                    sum(increments) / max(1, len(increments)) / 10, sum(v < 85 for _, v in pairs) / n], slope


def features(rows, p):
    nominal, cr, isf = p["hourly"], p["gramsPerUnit"], p["sensitivity"]
    if not all(isfinite(x) and x > 0 for x in (nominal, cr, isf)):
        raise ValueError("Invalid synthetic profile")
    applied = Cascade(46, 3, nominal / HOUR)
    scheduled = Cascade(46, 3, nominal / HOUR)
    fast, slow = Cascade(21, 2), Cascade(61, 2)
    signals = list(readings(rows))
    base = nominal / HOUR
    basal = sequential([base] * HOUR)
    for t in STEPS:
        prior = rows[t-HOUR:t]
        n, low, x, slope = glucose(signals[t-HOUR:t])
        insulin, reference, carbs, net = [], [], [], []
        for r in prior:
            grams = r["reported"] + r["rescue"]
            i = applied.advance(r["total"])
            insulin.append(i)
            reference.append(scheduled.advance(base + r["reported"]/cr))
            digest = (fast.advance(grams * .46) + slow.advance(grams * .54)) / cr
            carbs.append(digest)
            net.append(isf * (base + digest - i))
        if x:
            m = sequential(r["reported"]/cr for r in prior)
            i, ref, balance = sequential(insulin), sequential(reference), sequential(net)
            x.extend([
                log1p(sequential(r["reported"] for r in prior)/30), sequential(r["rescue"] for r in prior)/15,
                log1p(sequential(r["total"] for r in prior)/basal),
                sequential(r["rate"] for r in prior)/HOUR/basal, (sequential(r["meal"] for r in prior)-m)/(basal+m),
                log1p(ref/basal), log1p(i/basal), log1p(sequential(carbs)/basal), i/ref-1,
                log1p(sequential(applied.stock)/basal), log1p(sequential(fast.stock+slow.stock)/(cr*basal)),
                balance/50, (slope-balance)/(isf*i), (i-2*sequential(insulin[:6]))/i
            ])
        yield dict(step=t, count=n, minimum=low, features=[quantize(min(12, max(-12, v))) for v in x])


def validate_block(record, t):
    terms = record["features"]
    if set(record) != {"step", "count", "minimum", "features"} or record["step"] != t:
        raise ValueError(f"{t}: malformed landmark")
    if type(record["count"]) != int or not 0 <= record["count"] <= HOUR or type(record["minimum"]) != int:
        raise ValueError(f"{t}: illegal support count")
    if not (39 <= record["minimum"] <= 400 if record["count"] else record["minimum"] == -1):
        raise ValueError(f"{t}: inconsistent minimum")
    if type(terms) != list or len(terms) != (len(FIELDS) if record["count"] >= 8 else 0):
        raise ValueError(f"{t}: invalid feature width")
    if any(type(x) != int or abs(x) > 12*QUANTA for x in terms):
        raise ValueError(f"{t}: invalid feature encoding")


def audit(subject, seed, doc, raw):
    d = design(subject, seed)
    if doc["design"] != d or set(doc) != {"design", "blocks", "hourly", "sensitivity", "gramsPerUnit"}:
        raise ValueError(f"{subject}/{seed}: unexpected metadata or assignment")
    rows = parse(raw)
    validate_tape(d, rows)
    results = []
    for t, block, independent in zip(STEPS, doc["blocks"], features(rows, doc), strict=True):
        validate_block(block, t)
        if block != independent:
            mismatch = {k: (a, b) for k, a, b in zip(FIELDS, block["features"], independent["features"]) if a != b}
            raise ValueError(f"{subject}/{seed} at {t}: inconsistent observations or feature mismatch {mismatch}")
        target = fmean(log(r["peripheral"] / r["scale"]) for r in rows[t-HOUR:t])
        if not isclose(target, fmean(hidden(d, k) for k in range(t-HOUR, t)) - d["profileOffset"]/1000, abs_tol=1e-12):
            raise ValueError(f"{t}: inconsistent effective change")
        if rows[t]["state"] not in ("waiting", "tracking", "guarded", "adapting"):
            raise ValueError(f"{t}: unexpected historical controller state")
        terms = block["features"] or [""] * len(FIELDS)
        results.append(dict(subject=subject, seed=seed, step=t, count=block["count"], minimum=block["minimum"],
                            target=quantize(target, 10**8), last_log=quantize(hidden(d, t-1), 10**8),
                            previous_factor=quantize(rows[t]["factor"], 10**8), **dict(zip(FIELDS, terms, strict=True))))
    return results
