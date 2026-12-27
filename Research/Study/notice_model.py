"""TA-09 rank thresholds and synthetic invitation decisions, implemented independently of Swift."""
from collections import defaultdict

from notice import (CALIBRATION, DIRECTIONS, FAMILIES, HORIZON, WIDTH, features, insufficient)

SCALE = 100_000_000
# Absolute upper bounds per window, regardless of controller or incident.
BOUNDS = tuple(item for ticks in (12, 36, 72, 216)
               for item in ([ticks] * 7 + [400*ticks, 400, 400, 400]))


def bound(row):
    numbers = row["weights"]
    if (len(numbers) != WIDTH or any(type(x) is not int for x in [*numbers, row["intercept"]])
            or (row.get("threshold") is not None and type(row["threshold"]) is not int)):
        raise ValueError("Invalid rank coefficients")
    maximum = abs(row["intercept"]) + sum(abs(w)*x for w, x in zip(numbers, BOUNDS, strict=True))
    if maximum > 2**63-1 or (row.get("threshold") is not None and abs(row["threshold"]) > 2**63-1):
        raise OverflowError("Not every admissible synthetic input fits in Int64")
    return maximum


def rank(row, vector):
    return row["intercept"] + sum(x * w for x, w in zip(vector, row["weights"], strict=True))


def threshold(clusters):
    ordered = sorted(clusters.values())
    index = (len(ordered) + 1) // 20
    value = ordered[index-1] if index else None
    return dict(n=len(ordered), index=index, threshold=value,
                below=sum(x < value for x in ordered) if index else 0)


def calibrate(rows, model, direction):
    if direction not in DIRECTIONS or not rows or any(x.seed not in CALIBRATION for x in rows):
        raise ValueError("Use only the independent calibration rows for one direction")
    partitions = {key: defaultdict(list) for key in FAMILIES}
    for item in rows:
        if item.open and item.event == direction:
            partitions[item.family][item.group].append(rank(model, item.vector))
    details = {}
    groups = []
    for family, clusters in partitions.items():
        minima = {key: min(values) for key, values in clusters.items()}
        details[family] = threshold(minima)
        for (person, seed, scenario), value in sorted(minima.items(), key=lambda pair: (pair[1], pair[0])):
            groups.append(dict(family=family, direction=direction, subject=person, seed=seed, scenario=scenario,
                               events=len(clusters[person, seed, scenario]), minimum=value))
    selected = [s["threshold"] for s in details.values()]
    return None if None in selected else min(selected), details, groups


def invite(models, vector, locked, incomplete):
    ranks = tuple(rank(models[direction], vector) for direction in DIRECTIONS)
    early = False
    if not locked:
        early = incomplete or any(models[direction]["threshold"] is None or value >= models[direction]["threshold"]
                                  for direction, value in zip(DIRECTIONS, ranks, strict=True))
    return ranks, early


def prospective(models, known, locked):
    """The main rule receives exactly 18 hours and the single bit of review history."""
    return invite(models, features(known), locked, insufficient(known, 216))


def late_signal(last):
    return insufficient(last, HORIZON) or any(x is not None and x < 70 for x in last)
