"""TA-06b independently reconstruct both sensor streams, every rescue, and the per-world counts."""
from functools import lru_cache
from hashlib import sha256
import json
import math
from statistics import median

import numpy as np

from campaign import cases
from metrics import DAY, HOUR, LENGTH, START, parse, timing

PLANS = ("primary", "transfer", "validation")
ARMS = ("adapt", "combined")
PRESSURE = {"pressure10": (10, 6), "pressure24": (24, 9), "pressure48": (48, 14)}
FAULTS = (*PRESSURE, "repeated55", "driftHigh", "driftLow", "gap15")
ROUTES = ("10", "01", "11")
TRACES = [("ordinary", "00")] + [(f, r) for f in FAULTS for r in ROUTES]
ARRAYS = ("sensor", "rescueSensor", "tissue", "plasma", "factor", "rescue")
DURATION = LENGTH - START


def sources(plan):
    return [c for c in cases(plan, ARMS) if c.policy == "fixed"]


def start_clock(case):
    if 3 <= case.subject <= 10:
        return 0
    if 101 <= case.subject <= 108:
        return ((case.subject - 101) * 3 + (12 if case.seed == 8102 else 0)) * HOUR % DAY
    if 201 <= case.subject <= 208:
        return (65, 255, 400, 565, 730, 940, 1055, 1360)[case.subject-201] // 5
    raise ValueError(f"{case.key}: outside the matrix")


@lru_cache(maxsize=256)
def disturbance(fault, clock):
    offsets = np.zeros(LENGTH)
    elapsed = np.arange(DURATION)
    local = (elapsed + clock) % DAY
    x = offsets[START:]
    if fault in PRESSURE:
        amplitude, n = PRESSURE[fault]
        h = n // 2
        duration = np.arange(1, n+1)
        shape = np.where(duration <= h, (1 - np.exp(-duration / 2)) / (1 - math.exp(-h / 2)),
                         np.exp(-(duration-h) / 2))
        first = int(np.flatnonzero(local == 26)[0])
        for onset in (first, first + 3*DAY):
            x[onset:onset+n] = -amplitude * shape
    elif fault == "repeated55":
        for k in range(1, 10):
            x[local == k+29] = -55 * math.sin(k * math.pi / 10)
    elif fault in ("driftHigh", "driftLow"):
        x[:2*DAY] = 25
        ramp = 25 * np.arange(1, 7) / 6
        x[:6] = ramp
        x[2*DAY-6:2*DAY] = ramp[::-1]
        if fault == "driftLow":
            x *= -1
    elif fault == "gap15":
        x[np.isin(local, (25, 26, 27, 169, 170, 171))] = np.nan
    elif fault != "ordinary":
        raise ValueError(f"Unknown fault {fault}")
    offsets.setflags(write=False)
    return offsets


def observe(tissue, noise, extra):
    x = tissue + (noise + extra)
    # Round positive halves away from zero without adding 0.5 to numbers just below a tie.
    floor = np.floor(x)
    return np.clip(floor + (x - floor >= .5), 39, 400)


def verify_rescues(signal, actual):
    """Two low samples plus an elapsed six steps since any earlier rescue. Missing samples break a run."""
    low = signal < 65
    possible = np.flatnonzero(low[1:] & low[:-1]) + 1
    injections = np.zeros(LENGTH)
    last = -6
    for i in possible:
        if i >= last + 6:
            injections[i] = 15
            last = i
    if not np.array_equal(injections, actual):
        raise ValueError("Rescue rule differs from independently reconstructed events")


def inspect(trace, expected, noise, clock, ordinary=None):
    if (set(trace) != {"fault", "route", *ARRAYS} or (trace["fault"], trace["route"]) != expected):
        raise ValueError("Missing or unordered channel assignment")
    fault, route = expected
    values = {k: np.asarray(trace[k], dtype=float) for k in ARRAYS}
    if any(v.shape != (LENGTH,) for v in values.values()):
        raise ValueError("Incomplete trajectory")
    for field in ("plasma", "tissue", "factor", "rescue"):
        if not np.isfinite(values[field]).all() or (field != "rescue" and values[field].min() <= 0):
            raise ValueError("Inconsistent state")
    extra = disturbance(fault, clock)
    if ordinary is not None:
        first = int(np.flatnonzero(extra != 0)[0])
        for field in ARRAYS:
            stop = first + int(field in ("tissue", "plasma"))
            if not np.array_equal(values[field][:stop], ordinary[field][:stop], equal_nan=True):
                raise ValueError("Two worlds diverged before the first affected sample")
    for index, field in enumerate(("sensor", "rescueSensor")):
        actual = values[field]
        reference = observe(values["tissue"], noise, extra if route[index] == "1" else 0)
        if not np.array_equal(reference, actual, equal_nan=True):
            i = int(np.flatnonzero((reference != actual) & ~(np.isnan(reference) & np.isnan(actual)))[0])
            raise ValueError(f"{fault} {route}: wrong {field} at {i}")
    verify_rescues(values["rescueSensor"], values["rescue"])
    return values


def counts(values, scenario):
    cg = values["sensor"][START:]
    pg = values["plasma"][START:]
    rescued = values["rescue"][START:] > 0
    factors = values["factor"]
    pre = median(factors[START-DAY:START])
    response = timing(scenario, factors[START:], pre)
    used = int(np.isfinite(cg).sum())
    if not used:
        raise ValueError("No coverage")
    d2 = cg[DAY:2*DAY]
    return {
        "valid": used, "tir": int(((cg >= 70) & (cg <= 180)).sum()),
        "tbr70": int((cg < 70).sum()), "tbr54": int((cg < 54).sum()),
        "plasma_tir": int(((pg >= 70) & (pg <= 180)).sum()),
        "plasma_tbr70": int((pg < 70).sum()), "plasma_tbr54": int((pg < 54).sum()),
        "rescues": int(rescued.sum()), "rescue_at_least70": int((rescued & (pg >= 70)).sum()),
        "apparent54": int(((cg < 54) & (pg >= 70)).sum()),
        "hidden54": int(((cg >= 70) & (pg < 54)).sum()), "gap54": int((np.isnan(cg) & (pg < 54)).sum()),
        "response": int(response["false_shift"] if scenario == "stable" else response["response_h"] is not None),
        "d2_valid": int(np.isfinite(d2).sum()), "d2_tir": int(((d2 >= 70) & (d2 <= 180)).sum())
    }


def audit(plan, case, raw, evidence, reference):
    if sha256(raw).hexdigest() != reference:
        raise ValueError(f"{case.key}: 00 differs from the original trajectory")
    rows = parse(raw)
    noise = np.asarray([r["noise"] for r in rows])
    clock = start_clock(case)
    data = json.loads(evidence)
    if set(data) != {"clock", "traces"} or data["clock"] != clock or len(data["traces"]) != len(TRACES):
        raise ValueError("Wrong number of traces or clock")
    header = dict(plan=plan, arm=case.arm, subject=case.subject, seed=case.seed, scenario=case.scenario,
                  source_sha256=reference, diagnostic_sha256=sha256(evidence).hexdigest())
    results, baseline = [], None
    for trace, assignment in zip(data["traces"], TRACES, strict=True):
        world = inspect(trace, assignment, noise, clock, baseline)
        if assignment == ("ordinary", "00"):
            baseline = world
            for key, name in (("factor", "factor"), ("sensor", "cgm"), ("rescue", "rescue"), ("plasma", "plasma")):
                if not np.array_equal(world[key], [r[name] for r in rows]):
                    raise ValueError("Nominal diagnostic and CSV disagree")
        results.append({**header, "fault": trace["fault"], "route": trace["route"], **counts(world, case.scenario)})
    return results
