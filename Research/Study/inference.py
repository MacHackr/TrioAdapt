"""Audit a frozen case list, pair within subject/seed, and bootstrap entire virtual profiles."""
from __future__ import annotations

import csv
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
import math
from pathlib import Path
import re
from statistics import median

import numpy as np

from campaign import cases
from metrics import Case, HOUR, LENGTH, START

REPLICATES = 10_000
RANDOM_STATE = 20261226
ID = ("arm", "subject", "seed", "scenario", "policy", "option")
DIGEST = ("sha256", "stimuli")
OPTIONAL = ("response_h", "return_h", "false_shift", "hit24", "hit48", "hit72", "hit144")
COUNTS = ("episodes70", "episodes54", "longest_low_min", "edits", "rescues", "waiting", "fallback",
          "reviews_up", "reviews_down", "reviews_blocked", "reviews_limit", "reviews_inadequate", "reviews_stable")
ZONES = ("tir", "tbr70", "tbr54", "tar180", "tar250")
MAIN_ZONES = ("tir", "tbr70", "tbr54")
DAILY = tuple(f"d{d}_{metric}" for d in range(1, 7) for metric in MAIN_ZONES)
PLASMA = tuple("plasma_" + metric for metric in ZONES)
MEASURES = (*ZONES, *PLASMA, *COUNTS, "coverage", "mean", "cv", "plasma_mean", "plasma_cv",
            "nadir", "daily_total", "final_relative", *DAILY)
HASH = re.compile(r"[0-9a-f]{64}")
INTERVALS = LENGTH - START
FIELDS = set((*ID, *DIGEST, *OPTIONAL, *MEASURES, "min", "plasma_min", "plasma_coverage",
              "guarded", "active_changes", "pre_factor", "last_factor"))


def event_horizon(scenario):
    if scenario.startswith("pulse"):
        return 24
    if scenario.startswith("brief"):
        return 6
    if scenario == "reverse":
        return 72
    if scenario in ("up", "down", "rampUp", "rampDown", "mildUp", "mildDown", "strongUp", "strongDown"):
        return 144
    return None


def key(row):
    return Case(row["arm"], int(row["subject"]), int(row["seed"]), row["scenario"], row["policy"], row["option"])


def count_at(value: float, n: int) -> int:
    k = round(value * n / 100)
    if n <= 0 or not 0 <= k <= n or abs(100 * k / n - value) > 1e-10:
        raise ValueError(f"{value} is not a possible percentage over {n} intervals")
    return k


def check_row(raw, *, offered=None):
    if raw.keys() != FIELDS or any(x is None for x in raw.values()):
        raise ValueError("Malformed summary row")
    case = key(raw)
    if not all(HASH.fullmatch(raw[name]) for name in DIGEST):
        raise ValueError(f"{case.key}: malformed digest")
    values = {k: (None if v == "" and k in OPTIONAL else float(v))
              for k, v in raw.items() if k not in ID + DIGEST}
    if any(v is not None and not math.isfinite(v) for v in values.values()):
        raise ValueError(f"{case.key}: invalid number")
    for field in (*COUNTS, "guarded", "active_changes"):
        if not values[field].is_integer() or values[field] < 0:
            raise ValueError(f"{case.key}: invalid count {field}")
    if values["longest_low_min"] % 5 or values["longest_low_min"] > INTERVALS * 5:
        raise ValueError("Invalid duration")
    if min(values[k] for k in ("pre_factor", "last_factor", "final_relative", "nadir", "daily_total")) <= 0:
        raise ValueError("Invalid physiological state or ratio")
    if not math.isclose(values["last_factor"] / values["pre_factor"], values["final_relative"], abs_tol=1e-10):
        raise ValueError("Inconsistent terminal factor")
    if values["edits"] != values["reviews_down"] + values["reviews_up"]:
        raise ValueError("Contradictory review counts")
    reviews = sum(value for name, value in values.items() if name.startswith("reviews_"))
    opportunities = {"fixed": 0, "standard": 5, "strict": 5, "lenient": 5, "spaced": 2}
    if offered is not None:
        # Only TA-09 has a separate, independently verified invitation log.
        if (case.policy not in ("daily", "unlocked", "spaced", "notice", "late")
                or type(offered) is not int or not 0 <= offered <= 5):
            raise ValueError("Invalid external invitation count")
        if ((case.policy == "daily" and offered != 5) or (case.policy == "spaced" and offered != 2)
                or (case.policy in ("unlocked", "notice", "late") and values["reviews_blocked"] != 0)):
            raise ValueError("Contradictory TA-09 invitations")
        opportunities[case.policy] = offered
    if reviews != opportunities.get(case.policy) or values["edits"] > min(3, reviews):
        raise ValueError("Unexpected number of reviews")
    if case.policy == "spaced" and (values["reviews_blocked"] or values["reviews_limit"]):
        raise ValueError("Two 48-hour opportunities cannot hit the cooldown or scale limit")
    if case.option == "noRescue" and values["rescues"] != 0:
        raise ValueError("Rescue recorded in no-rescue arm")
    if not 0 < values["coverage"] <= 100 or values["plasma_coverage"] != 100:
        raise ValueError("Invalid coverage")
    observed = count_at(values["coverage"], INTERVALS)
    expected = INTERVALS - (6 * 4 * HOUR if case.scenario == "gap" else 0)
    if observed != expected:
        raise ValueError("Unplanned gap")
    for prefix, total in (("", observed), ("plasma_", INTERVALS)):
        counts = {z: count_at(values[prefix + z], total) for z in ZONES}
        if (counts["tir"] + counts["tbr70"] + counts["tar180"] != total
                or counts["tbr54"] > counts["tbr70"] or counts["tar250"] > counts["tar180"]):
            raise ValueError("Inconsistent glycaemic zones")
    # The TA-01 measurement outage has the same length every day.
    if observed % 6:
        raise ValueError("Unexpected daily coverage pattern")
    for zone in MAIN_ZONES:
        day_sum = sum(count_at(values[f"d{d}_{zone}"], observed // 6) for d in range(1, 7))
        if day_sum != count_at(values[zone], observed):
            raise ValueError(f"Daily percentages do not reconstruct {zone}")
    horizon = event_horizon(case.scenario)
    recovery = 144 - horizon if case.scenario.startswith(("brief", "pulse")) else None
    for name, end in (("response_h", horizon), ("return_h", recovery)):
        h = values[name]
        if h is not None and (end is None or not 6 <= h <= end or not math.isclose(round(h * HOUR), h * HOUR)):
            raise ValueError("Event outside the risk window or time grid")
    if (values["false_shift"] is not None if horizon else values["false_shift"] not in (0, 1)):
        raise ValueError("Unexpected value for reference shift")
    response = values["response_h"]
    for period in (24, 48, 72, 144):
        hit = values[f"hit{period}"]
        expected_hit = int(response is not None and response <= period) if horizon else None
        if hit != expected_hit:
            raise ValueError("Response and cumulative detection disagree")
    return case, {**values, **{k: raw[k] for k in DIGEST}}


def load(path: Path, expected: list[Case]):
    """Require the exact unique planned cells. No pairwise deletion of inconvenient rows."""
    wanted = set(expected)
    if len(wanted) != len(expected):
        raise ValueError("Nonunique planned cells")
    seen = {}
    with path.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError("Missing or repeated column headings")
        for raw in reader:
            case, row = check_row(raw)
            if case in seen or case not in wanted:
                raise ValueError(f"Duplicate or unexpected record {case.key}")
            seen[case] = row
    if missing := wanted - set(seen):
        raise ValueError(f"Missing {len(missing)} planned records, for instance {next(iter(missing)).key}")
    return seen


@dataclass(frozen=True)
class Pair:
    subject: int
    seed: int
    left: dict
    right: dict

    @property
    def label(self):
        return f"{self.subject:03}/{self.seed}"


def grouped(plan: str, values: dict, left: str, right: str):
    groups = defaultdict(list)
    for a in cases(plan, [left]):
        b = Case(right, a.subject, a.seed, a.scenario, a.policy, a.option)
        x, y = values[a], values[b]
        if x["stimuli"] != y["stimuli"] or x["coverage"] != y["coverage"]:
            raise ValueError(f"Unpaired exposure {a.key} vs {b.key}")
        groups[(a.scenario, a.policy, a.option)].append(Pair(a.subject, a.seed, x, y))
    return groups


def exact(row, name):
    """Use integer tick counts for the sign of primary endpoints before rounding."""
    if name in ZONES or name in PLASMA or name in DAILY:
        n = INTERVALS if name in PLASMA else count_at(row["coverage"], INTERVALS)
        if name in DAILY:
            n //= 6
        return Fraction(100 * count_at(row[name], n), n)
    if name in COUNTS:
        return int(row[name])
    return row[name]


@lru_cache(maxsize=8)
def clusters(size):
    generator = np.random.Generator(np.random.PCG64(RANDOM_STATE))
    return generator.integers(0, size, size=(REPLICATES, size))


def percentiles(means):
    """The decision metrics remain rational through interpolation of both percentiles."""
    size = len(means)
    if all(isinstance(x, Fraction) for x in means):
        scale = math.lcm(*(x.denominator for x in means))
        scaled = [int(x * scale) for x in means]
        if max(map(abs, scaled)) * size > np.iinfo(np.int64).max:
            raise OverflowError("Bootstrap integer scale exceeds int64")
        draws = np.sort(np.asarray(scaled, dtype=np.int64)[clusters(size)].sum(axis=1))

        def percentile(numerator):
            k, w = divmod(numerator * (len(draws) - 1), 40)
            return Fraction((40 - w) * int(draws[k]) + w * int(draws[k + 1]), 40 * scale * size)
        return percentile(1), percentile(39)
    draws = np.asarray(means, dtype=float)[clusters(size)].mean(axis=1)
    return np.quantile(draws, (0.025, 0.975), method="linear")


def estimate(pairs, left, right):
    if not pairs or len(pairs) != len(left) or len(left) != len(right):
        raise ValueError("Nonempty paired vectors required")
    diffs = [a - b for a, b in zip(left, right, strict=True)]
    profiles = defaultdict(list)
    for pair, diff in zip(pairs, diffs, strict=True):
        profiles[pair.subject].append(diff)
    if len(set(map(len, profiles.values()))) != 1:
        raise ValueError("Profile clusters must be balanced")
    def average(values):
        total = sum(values)
        if isinstance(total, (int, Fraction)):
            return Fraction(total, len(values))
        return math.fsum(values) / len(values)
    means = [average(profiles[p]) for p in sorted(profiles)]
    lo, hi = percentiles(means)
    low = min(range(len(diffs)), key=diffs.__getitem__)
    high = max(range(len(diffs)), key=diffs.__getitem__)
    return {
        "left": float(sum(left) / len(pairs)), "right": float(sum(right) / len(pairs)),
        "difference": float(average(diffs)), "lo": float(lo), "hi": float(hi),
        "lower": sum(v < 0 for v in diffs), "equal": sum(v == 0 for v in diffs), "higher": sum(v > 0 for v in diffs),
        "profiles_lower": sum(v < 0 for v in means), "profiles_equal": sum(v == 0 for v in means),
        "profiles_higher": sum(v > 0 for v in means),
        "min_delta": float(diffs[low]), "min_case": pairs[low].label,
        "max_delta": float(diffs[high]), "max_case": pairs[high].label,
    }


def describe_timing(values, name: str, horizon: int):
    observed = [r[name] for r in values if r[name] is not None]
    if any(not 6 <= x <= horizon for x in observed):
        raise ValueError(f"Event outside risk window for {name}")
    n = len(values)
    censored = n - len(observed)
    return {
        "at_risk": n, "events": len(observed), "censored": censored,
        "median_responders": float(median(observed)) if observed else None,
        "restricted_mean": (math.fsum(observed) + censored * horizon) / n if n else None,
        "horizon_h": horizon,
        **{f"by{h}": sum(x <= h for x in observed) if h <= horizon else None for h in (6, 12, 24, 48, 72, 144)},
    }
