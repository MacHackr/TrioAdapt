"""TA-10a passive tracking. These results do not describe closed-loop glucose performance."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from statistics import median, fmean

import numpy as np

from fork_runner import publish, table
from prefix import sha
from prefix_series import encode
from regime_filter import coarse, discretize, error_rps, likelihood, parameters_by_case, run, summarize
from regime_network import distribution
from regime_select import OUTPUT, prerequisites, selected
from regime_state_parity import CODE, SUPPORT, GENERATED
from regime_table import GRID, TARGET, read, QUANTA
from regime_audit import HOUR, DAY, LENGTH, STEPS

AXIS = np.asarray(STEPS)
METHODS = ("joint", "long", "zero", "hour", "neutral", "previous")
UNCERTAIN = METHODS[:4]


def states(archive, classifier, p):
    count, logits = parameters_by_case(archive, classifier)
    base = likelihood(count, logits, classifier.logPrior)
    for method in METHODS[:3]:
        result = summarize(run(p, count, base, method))
        yield method, result["change"], result["effective"], result["probability"]
    one = logits.copy()
    one[count < 8] = classifier.logPrior
    hourly = distribution(one.reshape(-1, 11)/QUANTA).reshape(one.shape)
    mean = hourly @ GRID
    yield "hour", mean, mean, coarse(hourly)
    flat = np.zeros_like(mean)
    yield "neutral", flat, flat, discretize(flat)
    previous = np.log(archive.blocks["previous_factor"].to_numpy().reshape(mean.shape)/10**8)
    yield "previous", previous, previous, discretize(previous)


def delay(origin, stop, hits):
    """Only whole hours inside the phase. Reported states after time-only updates remain part of the estimate."""
    valid = (AXIS-HOUR >= origin) & (AXIS <= stop)
    times = AXIS[valid]
    if len(times) < 6:
        return None
    windows = np.convolve(np.asarray(hits[valid], dtype=np.int64), np.ones(6, dtype=np.int64), "valid")
    where = np.flatnonzero(windows >= 5)
    return float((times[where[0]+5]-origin)/HOUR) if len(where) else None


def reference(values, step):
    before = values[AXIS <= step]
    if len(before) < 12:
        raise ValueError("Too early for the previous 12 observations")
    return float(np.median(before[-12:]))


def shift(values, start, stop, amount):
    since = values - reference(values, start)
    signed = np.sign(amount)*since
    return (delay(start, stop, signed >= abs(amount)/2), delay(start, stop, signed <= -abs(amount)/2))


def timing(d, estimate):
    kind = d["shape"]
    onset = d["onset"]
    result = dict(false_shift=None, first_possible=0, response_h=None, wrong_h=None,
                  return_possible=0, return_h=None, second_possible=0, second_h=None, second_wrong_h=None)
    if kind == "stable":
        up, down = shift(estimate, onset, LENGTH, .24)
        result["false_shift"] = int(up is not None or down is not None)
        return result
    if kind == "oscillation":
        return result
    stop = LENGTH
    if kind in ("pulse", "separated"):
        stop = onset + d["duration"]
    elif kind in ("reversal", "second"):
        stop = onset + DAY + d["duration"]
    first = d["change"]/1000
    hit, wrong = shift(estimate, onset, stop, first)
    result.update(first_possible=1, response_h=hit, wrong_h=wrong)
    if kind in ("pulse", "separated"):
        end = LENGTH if kind == "pulse" else stop+d["separation"]
        returned = delay(stop, end, np.abs(estimate-reference(estimate, onset)) <= .10+1e-12)
        result.update(return_possible=1, return_h=returned)
    elif kind in ("reversal", "second"):
        diff = -2*first if kind == "reversal" else d["secondary"]/1000-first
        if abs(diff) > 1e-12:
            late, reversed_late = shift(estimate, stop, LENGTH, diff)
            result.update(second_possible=1, second_h=late, second_wrong_h=reversed_late)
    return result


def probability_checks(p, actual):
    """Evaluate the reported direction and the central interval on the nearest shift class."""
    if p.shape != (*actual.shape, 7) or not np.all(np.abs(p.sum(axis=-1)-1) <= 1e-10):
        raise ValueError("Unnormalized latent distribution")
    below, above = p[..., :3].sum(-1), p[..., 4:].sum(-1)
    high = (above >= .8) | (below >= .8)
    direction = np.where(above >= below, 1, -1)
    correct = high & (direction*actual > 0)
    cdf = p.cumsum(-1)
    lo = (cdf < .05).sum(axis=-1)
    hi = (cdf < .95).sum(axis=-1)
    nearest = np.clip(np.sign(actual)*np.floor(np.abs(actual)/.12+.5), -3, 3) + 3
    return dict(certain=high.sum(-1), correct=correct.sum(-1), incorrect=(high & ~correct).sum(-1),
                opposite=(high & (direction*actual < 0)).sum(-1), neutral=(high & (actual == 0)).sum(-1),
                covered=((lo <= nearest) & (nearest <= hi)).sum(-1),
                width=(hi-lo).sum(-1))


def cases(archive, classifier, p):
    profiles = archive.sources.to_dict("records")
    shape = (len(profiles), len(AXIS))
    actual = archive.blocks.last_log.to_numpy().reshape(shape)/10**8
    global_effect = actual - archive.sources.profileOffset.to_numpy()[:, None]/1000
    probability = discretize(actual)
    result = []
    for method, change, effective, masses in states(archive, classifier, p):
        estimates = dict(rps=error_rps(masses, probability).mean(axis=-1),
                         bias=(change-actual).mean(axis=-1), mae=np.abs(change-actual).mean(axis=-1),
                         effective_mae=np.abs(effective-global_effect).mean(axis=-1))
        checks = probability_checks(masses, actual)
        for i, d in enumerate(profiles):
            entry = dict(method=method, model="simglucose" if d["subject"] <= 2 else "hovorka",
                         subject=d["subject"], seed=d["seed"], shape=d["shape"], history=d["history"],
                         signal=d["signal"], change=d["change"], onset=d["onset"], hours=len(AXIS),
                         unsupported=len(AXIS)-d["eligible"])
            entry.update({key: float(values[i]) for key, values in estimates.items()})
            entry.update({key: int(values[i]) if method in UNCERTAIN else None for key, values in checks.items()})
            entry.update(timing(d, change[i]))
            result.append(entry)
    return result


def aggregate(rows):
    if not rows or len({r["method"] for r in rows}) != 1:
        raise ValueError("Expected one method for an aggregate")
    output = dict(histories=len(rows), hours=sum(r["hours"] for r in rows),
                  unsupported=sum(r["unsupported"] for r in rows))
    for key in ("rps", "mae", "bias", "effective_mae"):
        output[key] = fmean(r[key] for r in rows)
    for key in ("certain", "correct", "incorrect", "opposite", "neutral", "covered", "width"):
        output[key] = sum(r[key] for r in rows) if rows[0]["method"] in UNCERTAIN else None
    for name in ("response", "wrong", "return", "second", "second_wrong"):
        k = name+"_h"
        times = [r[k] for r in rows if r[k] is not None]
        output[name+"_n"] = len(times)
        output[name+"_by24"] = sum(x <= 24 for x in times)
        output[name+"_by48"] = sum(x <= 48 for x in times)
        output[name+"_median_h"] = median(times) if times else None
    for key in ("first_possible", "return_possible", "second_possible"):
        output[key] = sum(r[key] for r in rows)
    output["stable_n"] = sum(r["false_shift"] is not None for r in rows)
    output["false_shifts"] = sum(r["false_shift"] == 1 for r in rows)
    recognized = [r for r in rows if r["return_possible"] and r["response_h"] is not None]
    output["prior_hit"] = len(recognized)
    output["return_after_hit"] = sum(r["return_h"] is not None for r in recognized)
    return output


def summary(rows):
    groups = []
    for model in ("simglucose", "hovorka"):
        for method in METHODS:
            subset = [r for r in rows if r["model"] == model and r["method"] == method]
            for key in ("all", "shape", "signal", "history", "direction", "subject"):
                def group(r):
                    if key == "direction":
                        return "up" if r["change"] > 0 else "down"
                    return r.get(key, "all")
                valid = [r for r in subset if key != "direction" or r["first_possible"] == 1]
                for label in sorted(set(map(group, valid))):
                    cells = [r for r in valid if group(r) == label]
                    groups.append(dict(model=model, method=method, by=key, level=label, **aggregate(cells)))
    return groups


def prerequisite(group):
    receipt = OUTPUT/(group+"-parity.json")
    record = json.loads(receipt.read_bytes())
    pieces = (CODE, SUPPORT, GENERATED, Path(__file__).with_name("regime_state_parity.py"),
              TARGET/(group+"-manifest.json"), OUTPUT/"parameters.json")
    expected = {p.name: sha(p.read_bytes()) for p in pieces}
    if (record["inputs"] != expected or record["group"] != group or record["tolerance"] != 1e-9 or
            [r["method"] for r in record["cases"]] != ["joint", "long", "zero", "joint-edits-missing"]):
        raise ValueError("Missing or altered transfer checks")
    for item in record["cases"]:
        if (item["cell_count"] != 384*len(AXIS)*65 or item["estimates"] != 384*len(AXIS)*8
                or not 0 <= item["largest_cell_error"] <= 1e-9 or not 0 <= item["largest_summary_error"] <= 1e-9):
            raise ValueError("Incomplete Swift agreement")
    return sha(receipt.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    checks = {name: prerequisite(name) for name in ("calibration", "test")}
    classifier, p = prerequisites(), selected()
    data = read("test")
    source = cases(data, classifier, p)
    reports = summary(source)
    raw, grouped = table(source), table(reports)
    if Counter(r["method"] for r in source) != {k: 384 for k in METHODS}:
        raise ValueError("Incomplete passive test study")
    evidence = dict(checks=checks, source_sha256=sha(Path(__file__).read_bytes()),
                    per_history_sha256=sha(raw), summary_sha256=sha(grouped), parameters=p.index)
    for name, result in (("test-cases.csv", raw), ("test-tracking.csv", grouped),
                         ("test-tracking.json", encode(evidence))):
        if args.write:
            publish(OUTPUT, name, result)
        if (OUTPUT/name).read_bytes() != result:
            raise ValueError("Inconsistent passive evaluation")
    for r in reports:
        if r["by"] == "all":
            print(r["model"], r["method"], "RPS", round(r["rps"], 6), "MAE", round(r["mae"], 5),
                  "hit/missed", r["response_n"], r["first_possible"]-r["response_n"])


if __name__ == "__main__":
    main()
