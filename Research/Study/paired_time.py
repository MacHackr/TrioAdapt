"""TA-13 synthetic paired-time measures. Distances are diagnostics, never controller signals."""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import numpy as np

from metrics import DAY, HOUR, LENGTH, SCENARIOS, START, WINDOW, timing

N = LENGTH - START
CUTS = (5, 10, 20)
CHECKS = (24, 48, 72, 120)
DIRECTIONS = ("up", "down")
EVENTS = tuple(s for s in SCENARIOS if s != "stable")
PULSES = ("pulseUp", "pulseDown")
LEVELS = ("cgm", "plasma")
INDICATORS = ("inside", "below70", "below54")


def counts(values):
    return dict(inside=int(np.count_nonzero((values >= 70) & (values <= 180))),
                below70=int(np.count_nonzero(values < 70)),
                below54=int(np.count_nonzero(values < 54)))


def clocks(distance, limit):
    """All fully observed trailing windows. No breach and unresolved end have different encodings."""
    x = np.asarray(distance)
    if (limit not in CUTS or x.ndim != 1 or len(x) < WINDOW or np.any(x < 0)
            or not np.isfinite(x).all()):
        raise ValueError("Invalid distance sequence or comparison scale")
    accumulated = np.empty(len(x)+1, dtype=np.int64)
    accumulated[0] = 0
    np.cumsum(x <= limit, out=accumulated[1:])
    ok = 5*(accumulated[WINDOW:]-accumulated[:-WINDOW]) >= 4*WINDOW
    missed, passed = np.flatnonzero(~ok), np.flatnonzero(ok)
    n = len(x)
    first = WINDOW+int(passed[0]) if passed.size else None
    last_miss = WINDOW+int(missed[-1]) if missed.size else None
    final = 0 if last_miss is None else (None if last_miss == n else last_miss+1)
    result = dict(limit=limit, ticks=n, windows=len(ok), violations=int(missed.size),
                  clean=int(last_miss is None), first_pass=first, last_miss=last_miss,
                  relapse=int(first is not None and last_miss is not None and last_miss > first),
                  permanent=final, unresolved=int(final is None), restricted=n if final is None else final)
    for h in CHECKS:
        result[f"by{h}"] = int(final is not None and final <= h*HOUR) if h*HOUR <= n else None
    return result


def first_difference(x: Sequence, y: Sequence):
    if len(x) != len(y):
        raise ValueError("Different time axes")
    return next((i for i, (a, b) in enumerate(zip(x, y, strict=True)) if a != b), None)


@dataclass(frozen=True)
class Observed:
    cgm: np.ndarray
    plasma: np.ndarray
    factor: np.ndarray
    rescue: np.ndarray

    def __post_init__(self):
        if any(x.shape != (N,) or not np.isfinite(x).all() for x in
               (self.cgm, self.plasma, self.factor, self.rescue)):
            raise ValueError("Observation window is incomplete")
        if (np.any(self.cgm < 39) or np.any(self.cgm > 400) or np.any(self.cgm != np.rint(self.cgm))
                or np.any(self.plasma <= 0) or np.any(self.factor <= 0)
                or np.any((self.rescue != 0) & (self.rescue != 1))):
            raise ValueError("Invalid virtual observations")

    def absolute(self, start, end):
        if not 0 <= start < end <= N:
            raise ValueError("Invalid interval")
        result = {"rescues": int(self.rescue[start:end].sum())}
        for level in LEVELS:
            result.update({f"{level}_{key}": val for key, val in counts(getattr(self, level)[start:end]).items()})
        return result


def locations(scenario, changed: Observed, stable: Observed):
    if scenario not in EVENTS:
        raise ValueError("Use only sustained changes or 24-hour pulses")
    begin = DAY if scenario in PULSES else 0
    for level in LEVELS:
        delta = getattr(changed, level)[begin:]-getattr(stable, level)[begin:]
        distance = np.abs(delta)
        for limit in CUTS:
            yield dict(level=level, begin=begin, **clocks(distance, limit),
                       difference=float(delta.mean()), absolute=float(distance.mean()),
                       peak=float(np.max(distance)))


def blocks(changed: Observed, stable: Observed):
    for start in range(0, N, WINDOW):
        end = start+WINDOW
        row = dict(begin=start, end=end, **changed.absolute(start, end))
        row.update({"stable_"+k: v for k, v in stable.absolute(start, end).items()})
        for level in LEVELS:
            delta = getattr(changed, level)[start:end]-getattr(stable, level)[start:end]
            row[level+"_difference"] = float(delta.mean())
            row[level+"_absolute"] = float(np.abs(delta).mean())
        yield row


def ticks(value):
    if value is None:
        return None
    x = HOUR*value
    if not math.isfinite(x) or not math.isclose(x, round(x), rel_tol=0, abs_tol=1e-8) or not WINDOW <= x <= N:
        raise ValueError("Invalid completed-window duration")
    return round(x)


def factor_times(scenario, changed, stable, prior):
    if scenario not in EVENTS:
        raise ValueError("No matching change")
    ratio = (changed.factor/stable.factor).tolist()
    current = timing(scenario, ratio, 1.)
    pre = timing(scenario, changed.factor.tolist(), prior["pre_factor"])
    if any(pre[key] != prior[key] for key in ("response_h", "return_h", "hit24", "hit48", "hit72", "hit144")):
        raise ValueError("Earlier factor timing was not reproduced")
    return {f"{kind}_{label}": ticks(record[key]) for kind, record in (("twin", current), ("prior", pre))
            for key, label in (("response_h", "response"), ("return_h", "return"))}
