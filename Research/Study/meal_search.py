"""TA-07. Independent integer checks and ranking. Read FORK_SELECTION.md before use."""
from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import ceil, isfinite
from statistics import fmean

from forecast_search import ARMS, FAMILIES, FIELDS, WEIGHTS, differences, key, loss, order, validate_counts
from meal_forks import SCENARIOS, SUBJECTS

SEEDS = range(9061, 9067)
MATRIX = tuple(product(SUBJECTS, SEEDS, SCENARIOS, ARMS))
BASE = ("combined", -1)
CONSTANT = ("constant", -2)
WEIGHT = (1, 3, 7)
PENALTY = (0, 2, 6)
CANDIDATES = (BASE, CONSTANT, *product(("current", "memory"), range(9)))
HISTOGRAMS = ("counts", "assessed")
COLUMNS = ("arm", "index", *FIELDS, *(f"{group}_{k}" for group in HISTOGRAMS for k in range(4)))


def histogram(name, scene, counts, assessed):
    expected = 12 if scene == "unannounced" else 18
    for vector, total in ((counts, expected+6), (assessed, expected)):
        if (type(vector) is not list or len(vector) != 4 or
                any(type(x) is not int or x < 0 for x in vector) or sum(vector) != total):
            raise ValueError(f"Invalid event counts for {scene}")
        if (name == BASE[0] and vector[0] != total) or (name == CONSTANT[0] and vector[1] != total):
            raise ValueError(f"Control {name} has unexpected choices")
    if any(a > n for a, n in zip(assessed, counts, strict=True)):
        raise ValueError("Too many assessed choices")


def verify(result, candidate, base=None):
    if (set(result) != {"name", "index", "rows"} or type(result["index"]) is not int or
            candidate not in CANDIDATES or (result["name"], result["index"]) != candidate):
        raise ValueError("Unrecognised candidate or result")
    if (base is None) != (candidate == BASE):
        raise ValueError("Pair each non-baseline with the frozen combination")
    if len(result["rows"]) != len(MATRIX):
        raise ValueError("Incomplete matrix")
    cells = {}
    for expected, entry in zip(MATRIX, result["rows"], strict=True):
        if set(entry) != {"summary", *HISTOGRAMS}:
            raise ValueError("Missing or unexpected measurements")
        row = entry["summary"]
        validate_counts(row)
        ident = key(row)
        if ident != expected or ident in cells:
            raise ValueError(f"Duplicate or unexpected development case: {ident}")
        if base is not None and row["tape"] != base[ident]["summary"]["tape"]:
            raise ValueError(f"Exposure differs vs combination in {ident}")
        if row["policy"] == "standard" and cells[ident[:-1]+("fixed",)]["summary"]["tape"] != row["tape"]:
            raise ValueError("Exposure differs across review policies")
        histogram(candidate[0], row["scenario"], entry["counts"], entry["assessed"])
        cells[ident] = entry
    return cells


def flatten(candidate, cells):
    for ident in MATRIX:
        entry = cells[ident]
        yield dict(arm=candidate[0], index=candidate[1],
                   **{field: entry["summary"][field] for field in FIELDS},
                   **{f"{group}_{k}": value for group in HISTOGRAMS for k, value in enumerate(entry[group])})


def delta(series, baseline):
    changes = differences(series, baseline, ("outside", *WEIGHTS))
    changes["rescues"] = Fraction(sum(row["rescues"]-baseline[key(row)]["rescues"] for row in series), len(series))
    priority = sum(weight * max(0, changes[metric]) for metric, weight in WEIGHTS.items())
    priority += Fraction(4, 5) * max(0, changes["rescues"])
    return changes, priority


def rank(candidate, cells, base):
    arm, index = candidate
    if candidate not in CANDIDATES or set(cells) != set(MATRIX) or cells.keys() != base.keys():
        raise ValueError("Expected complete paired candidates")
    baseline = {k: v["summary"] for k, v in base.items()}
    positive, scores, details = Fraction(), [], {}
    for prefix, subjects in FAMILIES:
        entries = [cells[k] for k in sorted(cells) if k[0] in subjects]
        series = [r["summary"] for r in entries]
        changes, cost = delta(series, baseline)
        positive += cost
        losses = sorted(map(loss, series), reverse=True)
        mean, tail = fmean(losses), fmean(losses[:ceil(len(losses)/5)])
        score = .65 * mean + .35 * tail + 3 * max(0, float(changes["outside"]))
        scores.append(score)
        details.update({prefix+"_mean": mean, prefix+"_tail": tail, prefix+"_score": score,
                        prefix+"_priority": str(cost)})
        details.update({prefix+"_delta_"+name: float(value) for name, value in changes.items()})
        details.update({prefix+f"_level_{i}": sum(entry["assessed"][i] for entry in entries) for i in range(4)})
    if not all(map(isfinite, scores)):
        raise ValueError("Invalid secondary loss")
    weight, penalty = (WEIGHT[index//3], PENALTY[index % 3]) if index >= 0 else (None, None)
    return dict(arm=arm, index=index, weight=weight, penalty=penalty, n=len(cells),
                priority=str(positive), score=fmean(scores), **details)


def rank_all(data):
    if set(data) != set(CANDIDATES):
        raise ValueError("Incomplete ranking")
    rows = {c: rank(c, data[c], data[BASE]) for c in CANDIDATES}
    comparisons = [rows[BASE], rows[CONSTANT]]
    for name in ("current", "memory"):
        comparisons += sorted([rows[(name, i)] for i in range(9)], key=order)
    return comparisons, comparisons[-9]
