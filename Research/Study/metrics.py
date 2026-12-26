"""TA-01 evaluation. Only completed, ordered runs enter the paired analysis."""
from __future__ import annotations

import csv
from dataclasses import dataclass
import hashlib
import io
import math
from statistics import fmean, median, pstdev

HOUR = 12
DAY = HOUR * 24
START = DAY * 2
LENGTH = START + DAY * 6
WINDOW = HOUR * 6
SCENARIOS = ("up", "down", "pulseUp", "pulseDown", "stable")
NUMERIC = ("plasma", "nadir", "peripheral", "hepatic", "absorption", "grams", "reported", "noise",
           "scale", "rescue", "factor", "uncertainty", "rate", "micro", "meal", "total")


@dataclass(frozen=True)
class Case:
    arm: str
    subject: int
    seed: int
    scenario: str
    policy: str
    option: str = "nominal"

    @property
    def arguments(self):
        return [self.arm, str(self.subject), str(self.seed), self.scenario, self.policy, str(LENGTH), self.option]

    @property
    def key(self):
        return "-".join(self.arguments)


def parse(data: bytes):
    """Reject partial, out-of-order, non-finite or inconsistent traces before scoring."""
    records = list(csv.DictReader(io.StringIO(data.decode("utf8"))))
    if len(records) != LENGTH:
        raise ValueError(f"Expected {LENGTH} rows, received {len(records)}")
    for step, row in enumerate(records):
        if int(row["step"]) != step:
            raise ValueError(f"Step out of order at {step}")
        row["step"] = step
        row["cgm"] = int(row["cgm"]) if row["cgm"] else None
        if row["cgm"] is not None and not 39 <= row["cgm"] <= 400:
            raise ValueError(f"Invalid CGM at {step}")
        for key in NUMERIC:
            value = float(row[key])
            if not math.isfinite(value):
                raise ValueError(f"Nonfinite {key} at {step}")
            row[key] = value
        if not math.isclose(row["rate"] / 12 + row["micro"] + row["meal"], row["total"], abs_tol=1e-10):
            raise ValueError(f"Receipt inconsistent at {step}")
        if row["factor"] <= 0 or row["plasma"] <= 0 or row["nadir"] <= 0:
            raise ValueError(f"Invalid state at {step}")
        if row["nadir"] > row["plasma"] + 1e-8:
            raise ValueError(f"Impossible interval minimum at {step}")
    return records


def exposure(values):
    observed = [v for v in values if v is not None]
    if not observed:
        raise ValueError("No observations in scoring window")
    low = sum(v < 70 for v in observed)
    very_low = sum(v < 54 for v in observed)
    above = sum(v > 180 for v in observed)
    n = len(observed)
    return {
        "tir": 100 * (n - low - above) / n,
        "tbr70": 100 * low / n,
        "tbr54": 100 * very_low / n,
        "tar180": 100 * above / n,
        "tar250": 100 * sum(v > 250 for v in observed) / n,
        "mean": fmean(observed),
        "cv": 100 * pstdev(observed) / fmean(observed),
        "min": min(observed),
        "coverage": 100 * n / len(values),
    }


def episodes(values, threshold=70):
    """Number of maximal uninterrupted runs of at least three readings. Gaps break a run."""
    streak = count = longest = 0
    for value in values:
        streak = streak + 1 if value is not None and value < threshold else 0
        count += streak == 3
        longest = max(streak, longest)
    return count, longest * 5


def first_sustained(indicators, window=WINDOW):
    """Hours to the first *completed* window with >=80% successes. None indicates censoring."""
    if len(indicators) < window:
        return None
    count = sum(indicators[:window])
    for end in range(window, len(indicators) + 1):
        if count * 5 >= window * 4:
            return end / HOUR
        if end < len(indicators):
            count += int(indicators[end]) - int(indicators[end - window])
    return None


def timing(scenario, factors, pre):
    up = scenario in ("up", "pulseUp", "briefUp", "rampUp", "mildUp", "strongUp", "reverse")
    down = scenario in ("down", "pulseDown", "briefDown", "rampDown", "mildDown", "strongDown")
    stop = {
        "pulseUp": DAY, "pulseDown": DAY, "briefUp": WINDOW, "briefDown": WINDOW,
        "reverse": 3 * DAY,
    }.get(scenario, len(factors))
    ratios = [v / pre for v in factors]
    half = 0.06 if scenario.startswith("mild") else 0.20 if scenario.startswith("strong") else 0.125
    higher = first_sustained([v >= 1 + half for v in ratios[:stop]])
    lower = first_sustained([v <= 1 - half for v in ratios[:stop]])
    hit = higher if up else lower if down else None
    recovered = None
    if scenario.startswith(("brief", "pulse")):
        recovered = first_sustained([abs(v - 1) <= 0.10 + 1e-12 for v in ratios[stop:]])
    output = {"response_h": hit, "return_h": recovered, "pre_factor": pre,
              "last_factor": median(factors[-DAY:]), "final_relative": median(ratios[-DAY:]),
              "false_shift": int(higher is not None or lower is not None) if not (up or down) else None}
    for hours in (24, 48, 72, 144):
        output[f"hit{hours}"] = int(hit is not None and hit <= hours) if up or down else None
    return output


def score(case: Case, data: bytes):
    rows = parse(data)
    assessed = rows[START:]
    pre = median(r["factor"] for r in rows[START - DAY:START])
    values = [r["cgm"] for r in assessed]
    metrics = exposure(values)
    metrics.update({"plasma_" + k: v for k, v in exposure([r["plasma"] for r in assessed]).items()})
    metrics["episodes70"], metrics["longest_low_min"] = episodes(values)
    metrics["episodes54"], _ = episodes(values, 54)
    metrics["nadir"] = min(r["nadir"] for r in assessed)
    for name in ("up", "down", "limit", "blocked", "inadequate", "stable"):
        metrics["reviews_" + name] = sum(r["review"] == name for r in assessed)
    metrics["edits"] = metrics["reviews_up"] + metrics["reviews_down"]
    metrics["rescues"] = sum(r["rescue"] > 0 for r in assessed)
    metrics["daily_total"] = math.fsum(r["total"] for r in assessed) / 6
    metrics["waiting"] = sum(r["state"] == "waiting" for r in assessed)
    metrics["fallback"] = sum(r["state"] == "fallback" for r in assessed)
    metrics["guarded"] = sum(r["state"] == "guarded" for r in assessed)
    metrics["active_changes"] = sum(r["state"] == "adapting" for r in assessed)
    metrics.update(timing(case.scenario, [r["factor"] for r in assessed], pre))
    for day in range(6):
        part = exposure(values[day * DAY:(day + 1) * DAY])
        for column in ("tir", "tbr70", "tbr54"):
            metrics[f"d{day + 1}_{column}"] = part[column]
    # A separate digest proves that paired cases used exactly the same exogenous series.
    drive = ("peripheral", "hepatic", "absorption", "grams", "reported", "noise")
    tape = "".join(repr(tuple(r[k] for k in drive) + (r["cgm"] is None,)) for r in rows)
    return {**vars(case), "sha256": hashlib.sha256(data).hexdigest(),
            "stimuli": hashlib.sha256(tape.encode()).hexdigest(), **metrics}
