"""Audit swift evidence against the actual synthetic CGM stream and against the stored issued inputs."""
from __future__ import annotations

from math import fsum, isfinite

from metrics import HOUR, LENGTH
from pool_math import (ABS, TOTAL, Audit, EXPERTS, INITIAL, LOWER, UPPER,
                       close, label, mixture, require, schedule, unit)

BASE = ("arm", "subject", "seed", "scenario", "policy")
TICKS = ("step", "segment", "block")
MEASURED = ("basal", "meal", "activity", "change", "sensitivity")
OUTPUTS = ("value", "weight", "forecast", "unweighted", "bound")
FIELDS = frozenset((*TICKS, *MEASURED, *OUTPUTS, "inputs", "next", "weights", "raw", "factor", "uncertainty"))
ARCHIVE = (*BASE, *TICKS, *EXPERTS, *OUTPUTS)


def coordinates(case):
    return {k: getattr(case, k) for k in BASE}


def clean(row):
    require(row.keys() == FIELDS and all(type(row[k]) is int and row[k] >= 0 for k in TICKS))
    for k in ("inputs", "weights", "next"):
        require(isinstance(row[k], list) and len(row[k]) == 5 and all(map(unit, row[k])))
    for k in (*MEASURED, *OUTPUTS, "raw", "factor", "uncertainty"):
        require(type(row[k]) in (int, float) and isfinite(row[k]))
    require(.075 <= row["uncertainty"] <= .24 and .65 <= row["factor"] <= 1.45)


def checked(rows, records):
    """Use actual recorded sensor and profile clocks. Never accept a missing or extra hour."""
    require(isinstance(records, list) and records)
    for (step, segment, block, change, lowest), r in zip(schedule(rows), records, strict=True):
        clean(r)
        require((r["step"], r["segment"], r["block"]) == (step, segment, block),
                "Missing, misplaced or repeated prospective ticket")
        close(change, r["change"])
        value, weight = label(*(r[k] for k in MEASURED))
        close(value, r["value"])
        close(weight, r["weight"])
        close(r["factor"], rows[step]["factor"])
        close(r["uncertainty"], rows[step]["uncertainty"])
        yield r, lowest


def archive_rows(case, records):
    source = coordinates(case)
    for r in records:
        yield dict(**source, **{k: r[k] for k in TICKS}, **dict(zip(EXPERTS, r["inputs"], strict=True)),
                   **{k: float(r[k]) for k in OUTPUTS})


def extract(case, rows):
    """Sufficient columns for a second, raw-cache independent score and path computation."""
    keys = coordinates(case)
    for row in rows:
        require(tuple(row) == ARCHIVE and all(str(v) == row[k] for k, v in keys.items()))
        r = {k: int(row[k]) for k in TICKS}
        r.update({k: float(row[k]) for k in OUTPUTS})
        r["inputs"] = [float(row[k]) for k in EXPERTS]
        yield r, None


def audit(case, records, *, full):
    """A full audit also checks the applied limit, weight vector, next issue and clock."""
    clock = segment = -1
    count = segments = 0
    applied = 1.
    loss = bill = uniform = path = 0.
    worst = opposed = switches = 0
    masses = [0.]*5
    previous = None
    peak = None
    for r, lowest in records:
        event = r["step"]
        require(14 <= event < LENGTH and event > clock and 0 <= r["segment"] <= event)
        current = r["inputs"]
        if segment != r["segment"]:
            require(r["segment"] > segment and r["block"] == 0)
            require(clock == -1 or event - clock >= HOUR+2)
            for x in current:
                close(x, INITIAL)
            if previous is not None and previous.best_path is not None:
                path += previous.best_path
            segment = r["segment"]
            segments += 1
            model = Audit(case.arm)
            applied = 1.
            peak = None
        else:
            require(event - clock == HOUR and r["block"] == model.count)
            if full:
                require(current == issued, "Retrospective replacement of issued inputs")
        close(current[0], INITIAL)
        result = model.observe(current, r["value"], r["weight"])
        close(r["forecast"], result.forecast)
        close(r["unweighted"], result.equal)
        close(r["bound"], result.bound)
        if full:
            for a, b in zip(result.distribution, r["weights"], strict=True):
                close(a, b)
            issued = r["next"]
            close(issued[0], INITIAL)
            prediction = mixture(issued, model.weights)
            raw = 1/(LOWER+(UPPER-LOWER)*prediction)
            close(raw, r["raw"])
            applied = min(1 if lowest < 78 else 1.45,
                          max(.65, applied+min(0 if lowest < 94 else .055, max(-.08, raw-applied))))
            close(applied, r["factor"])
        count += 1
        loss += result.loss
        bill += result.bound
        uniform += result.flat_loss
        worst = max(worst, result.loss-result.bound)
        if (result.forecast-INITIAL)*(result.equal-INITIAL) < -ABS:
            opposed += 1
        leader = max(range(5), key=result.distribution.__getitem__)
        if peak is not None and peak != leader:
            switches += 1
        peak = leader
        masses = [x+y for x, y in zip(masses, result.distribution, strict=True)]
        previous = result
        clock = event
    require(0 < count < LENGTH//HOUR and loss <= bill+TOTAL)
    if case.arm == "pool":
        path += previous.best_path
        require(bill <= path+TOTAL)
    else:
        close(loss, uniform, TOTAL)
    weights = {"avg_"+k: v/count for k, v in zip(EXPERTS, masses, strict=True)}
    close(fsum(weights.values()), 1)
    return dict(**coordinates(case), hours=count, segments=segments, loss=loss, uniform=uniform,
                bound=bill, bestPath=path if case.arm == "pool" else None, maximumViolation=worst,
                opposed=opposed, leaderChanges=switches, **weights)
