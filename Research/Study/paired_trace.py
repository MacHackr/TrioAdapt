"""TA-13 raw-path checks. Ten histories must share a starting point and the exact disturbance tape."""
from __future__ import annotations

from dataclasses import dataclass
import itertools

import numpy as np

from cadence import audit
from inference import count_at
from metrics import DAY, LENGTH, SCENARIOS, START, exposure, parse
from paired_time import DIRECTIONS, LEVELS, N, Observed, first_difference
from prefix import HEADER, OUTPUTS, sha

POLICIES = ("fixed", "standard")
CELLS = tuple(itertools.product(SCENARIOS, POLICIES))
COLUMNS = tuple(HEADER.decode().strip().split(","))
MEASURED = ("cgm", "plasma", "rescue", "factor")
OUTCOMES = ("tir", "tbr70", "tbr54")
START_RETURN = START+DAY


def without(line, *excluded):
    values = line.rstrip(b"\n").split(b",")
    if len(values) != len(COLUMNS) or not set(excluded) <= set(COLUMNS):
        raise ValueError("Malformed trial record")
    return tuple(value for k, value in zip(COLUMNS, values, strict=True) if k not in excluded)


def need(scenario, tick):
    if (tick < START or scenario == "stable" or
            (scenario.startswith("pulse") and tick >= START_RETURN)):
        return 1.
    return 1.25 if scenario in ("up", "pulseUp") else .75


@dataclass(frozen=True)
class Trace:
    lines: list[bytes]
    stimuli: str
    observed: Observed
    reviews: tuple[str, ...]
    outputs: list[tuple]
    scales: list[float]

    @classmethod
    def load(cls, case, raw, expected):
        if (case.scenario, case.policy) not in CELLS or case.option != "nominal":
            raise ValueError("Unregistered event, clock or test regime")
        if sha(raw) != expected["sha256"] or not raw.startswith(HEADER) or raw.count(b"\n") != LENGTH+1:
            raise ValueError(f"{case.key}: partial, malformed or changed archive")
        records = parse(raw)
        audit(records, case.policy)
        lines = raw.splitlines(keepends=True)[1:]
        drive = []
        start, stop = COLUMNS.index("grams"), COLUMNS.index("review")
        for t, (r, line) in enumerate(zip(records, lines, strict=True)):
            if (r["cgm"] is None or r["absorption"] != 1
                    or r["peripheral"] != need(case.scenario, t) or r["peripheral"] != r["hepatic"]):
                raise ValueError(f"{case.key}/{t}: wrong model perturbation or missing nominal sensor")
            fields = line.rstrip(b"\n").split(b",")
            if len(fields) != len(COLUMNS):
                raise ValueError("Unexpected raw field count")
            drive.append(b",".join(fields[start:stop]))
        data = records[START:]
        series = [np.fromiter((r[k] for r in data), dtype=float, count=N) for k in MEASURED]
        result = Observed(series[0], series[1], series[3], series[2] > 0)
        reviews = tuple(r["review"] for r in data)
        if (sum(x in DIRECTIONS for x in reviews) != expected["edits"]
                or int(result.rescue.sum()) != expected["rescues"]):
            raise ValueError("Earlier event counts disagree")
        for level in LEVELS:
            published = "" if level == "cgm" else "plasma_"
            observed = exposure(getattr(result, level).tolist())
            if any(count_at(observed[k], N) != count_at(expected[published+k], N) for k in OUTCOMES):
                raise ValueError("Earlier outcomes disagree")
        return cls(lines, sha(b"\n".join(drive)), result, reviews,
                   [tuple(r[k] for k in OUTPUTS) for r in data], [r["scale"] for r in data])


def common(traces):
    """The first decision after the input changes is still made before the new physiology can act."""
    if set(traces) != set(CELLS):
        raise ValueError("All ten histories required")
    base = traces["stable", "fixed"]
    prefix = base.lines[:START]
    opening = without(base.lines[START], "peripheral", "hepatic", "nadir")
    for sc, rule in CELLS:
        tr = traces[sc, rule]
        if (tr.stimuli != base.stimuli or tr.lines[:START] != prefix
                or without(tr.lines[START], "peripheral", "hepatic", "nadir") != opening):
            raise ValueError("Nonshared exogenous conditions, previous observations or initial decision")
        if tr.lines[:START_RETURN] != traces[sc, "fixed"].lines[:START_RETURN]:
            raise ValueError("A daily review affected the previous day")
    return dict(invariant=base.stimuli, warmup=sha(b"".join(prefix)))


def fork(sustained: Trace, pulse: Trace):
    before = sustained.lines[:START_RETURN]
    if pulse.lines[:START_RETURN] != before:
        raise ValueError("A pulse could be distinguished before the true switch")
    omitted = ("peripheral", "hepatic", "nadir")
    common_decision = without(sustained.lines[START_RETURN], *omitted)
    if common_decision != without(pulse.lines[START_RETURN], *omitted):
        raise ValueError("A pulse received advance information about the upcoming reversal")
    seen = first_difference(sustained.observed.cgm[DAY:], pulse.observed.cgm[DAY:])
    outputs = first_difference(sustained.outputs[DAY:], pulse.outputs[DAY:])
    amount = first_difference([r[-1] for r in sustained.outputs[DAY:]], [r[-1] for r in pulse.outputs[DAY:]])
    factor = first_difference(sustained.observed.factor[DAY:], pulse.observed.factor[DAY:])
    review = first_difference(sustained.reviews[DAY:], pulse.reviews[DAY:])
    scale = first_difference(sustained.scales[DAY:], pulse.scales[DAY:])
    rescue = first_difference(sustained.observed.rescue[DAY:], pulse.observed.rescue[DAY:])
    differences = dict(sensor=seen, decision=outputs, total=amount, factor=factor,
                       review=review, profile=scale, rescue=rescue)
    if any(v is not None and (seen is None or v < seen or v < 1) for v in differences.values()):
        raise ValueError("The controller diverged before the first different observation")
    return dict(common_72h=sha(b"".join(before)), decision_at_return=sha(b",".join(common_decision)), **differences)


def intervention(daily: Trace, fixed: Trace):
    """Compare the first post-pulse day including its decision, stopping before any second review."""
    edits = [(i, s) for i, s in enumerate(daily.reviews) if s in DIRECTIONS]
    if any(i < DAY or i % DAY for i, _ in edits) or any(v != "none" for v in fixed.reviews):
        raise ValueError("Unexpected scheduled intervention or alternative fixed profile")
    first = daily.reviews[DAY]
    if first not in DIRECTIONS:
        for i in range(START_RETURN, START_RETURN+DAY):
            if without(daily.lines[i], "review") != without(fixed.lines[i], "review"):
                raise ValueError("Unequal post period without executed change")
    later = [(t, s) for t, s in edits if t > DAY]
    tick, event = later[0] if later else (None, None)
    if first in DIRECTIONS and tick is not None and tick < 3*DAY:
        raise ValueError("No second edit permitted within two days")
    a, b = daily.observed.absolute(DAY, 2*DAY), fixed.observed.absolute(DAY, 2*DAY)
    return dict(first=first, changed=int(first in DIRECTIONS), next_day=tick//DAY if tick else None,
                next_direction=event, edits=len(edits), different_end=int(daily.scales[-1] != fixed.scales[-1]),
                **{"daily_"+k: v for k, v in a.items()}, **{"fixed_"+k: v for k, v in b.items()})
