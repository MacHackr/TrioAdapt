"""TA-24. Paired states at equal times, never a transition between successive readings."""
from __future__ import annotations

from collections import Counter, defaultdict

from app_plasma import band, reconstruct
from inference import count_at, INTERVALS
from metrics import DAY

LABELS = {"target": (2,), "low70": (0, 1), "low54": (0,)}
METRICS = {"target": "tir", "low70": "tbr70", "low54": "tbr54"}
MATRIX = tuple(f"m{i}{j}_min" for i in range(4) for j in range(4))
GROUP = ("plan", "arm", "scenario", "policy", "offset", "signal", "day")
BOTH_WAYS = tuple(name + "_bidirectional" for name in LABELS)


def zones(record, signal):
    if signal == "model":
        return reconstruct(record["changes"])
    if signal != "sensor" or len(record["cgm"]) != INTERVALS:
        raise ValueError("Invalid clock")
    return [band(x) if x is not None else None for x in record["cgm"]]


def matrix(original, learner, *, allow_missing):
    """The row is Trio. Each column describes the other world at the very same index."""
    if not original or len(original) != len(learner):
        raise ValueError("Unpaired clocks")
    counts = [0] * 16
    missing = 0
    for i, j in zip(original, learner, strict=True):
        if i is None or j is None:
            if not allow_missing or i is not None or j is not None:
                raise ValueError("Incompatible missing periods")
            missing += 5
        else:
            if type(i) is not int or type(j) is not int or not (0 <= i < 4 and 0 <= j < 4):
                raise ValueError("Unknown observation band")
            counts[4*i+j] += 5
    if sum(counts) == 0:
        raise ValueError("No paired observations")
    return dict(observed_min=sum(counts), missing_min=missing, **dict(zip(MATRIX, counts, strict=True)))


def parts(row, inside):
    both = original_only = learner_only = 0
    for i in range(4):
        for j in range(4):
            value = row[f"m{i}{j}_min"]
            if i in inside:
                if j in inside:
                    both += value
                else:
                    original_only += value
            elif j in inside:
                learner_only += value
    return both, original_only, learner_only


def validate_split(row, name, original, learner):
    """Cross-check with two independent sets of clock indices, including all gaps."""
    included = LABELS[name]
    result = parts(row, included)
    a = {i for i, value in enumerate(original) if value in included}
    b = {i for i, value in enumerate(learner) if value in included}
    if result != (5*len(a & b), 5*len(a - b), 5*len(b - a)):
        raise ValueError("Clock partition and band matrix disagree")
    return result


def compare(original, learner, *, allow_missing):
    row = matrix(original, learner, allow_missing=allow_missing)
    for name in LABELS:
        both, a, b = validate_split(row, name, original, learner)
        row.update({name+"_both_min": both, name+"_trio_only_min": a, name+"_learner_only_min": b,
                    name+"_net_min": b-a, name+"_bidirectional": int(min(a, b) > 0)})
    return row


def verify_row(row, signal, day, trio, learner):
    if signal not in ("sensor", "model") or day not in range(7):
        raise ValueError("Invalid time slice")
    span = 5*(INTERVALS if day == 0 else DAY)
    if row["observed_min"] + row["missing_min"] != span or (signal == "model" and row["missing_min"]):
        raise ValueError("Wrong number of minutes")
    if day != 0 and signal == "model":
        # The original study only published whole-trace plasma counts.
        return
    prefix = "plasma_" if signal == "model" else (f"d{day}_" if day else "")
    n = row["observed_min"] // 5
    for name, field in METRICS.items():
        for side, expected in (("trio", trio), ("learner", learner)):
            result = row[name + "_both_min"] + row[name + "_" + side + "_only_min"]
            if result != 5 * count_at(expected[prefix+field], n):
                raise ValueError(f"Different {signal} {side} {name} total for day {day}")


def slices(untouched, adaptive, signal, reference, learned):
    original, learner = zones(untouched, signal), zones(adaptive, signal)
    if len(original) != INTERVALS or len(learner) != INTERVALS:
        raise ValueError("Incomplete six-day observation")
    details, totals = [], Counter()
    for day in range(7):
        slot = slice((day-1)*DAY, day*DAY) if day else slice(None)
        row = compare(original[slot], learner[slot], allow_missing=signal == "sensor")
        verify_row(row, signal, day, reference, learned)
        details.append(dict(day=day, **row))
        if day:
            totals.update(row)
    for key, value in details[0].items():
        if key != "day" and key not in BOTH_WAYS and totals[key] != value:
            raise ValueError(f"Day totals disagree for {key}")
    return details


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in GROUP)].append(row)
    result = []
    for key, items in groups.items():
        if len({(r["subject"], r["seed"]) for r in items}) != len(items):
            raise ValueError("Repeated pair in a time slice")
        group = dict(zip(GROUP, key, strict=True), pairs=len(items), profiles=len({r["subject"] for r in items}))
        for column in items[0]:
            if column not in GROUP and column not in ("subject", "seed"):
                group[column] = sum(r[column] for r in items)
        if sum(group[k] for k in MATRIX) != group["observed_min"]:
            raise ValueError("Aggregated minutes disagree")
        for name, inside in LABELS.items():
            shared, a, b = parts(group, inside)
            if (shared, a, b, b-a) != tuple(group[name + s] for s in
                                            ("_both_min", "_trio_only_min", "_learner_only_min", "_net_min")):
                raise ValueError("Aggregated within-pair differences disagree")
        result.append(group)
    return result
