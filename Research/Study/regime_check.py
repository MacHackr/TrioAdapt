"""Independent TA-10b reconstruction of profile edits, support, changing profiles and virtual receipts."""
from __future__ import annotations

from math import exp, isclose, log, log1p

import numpy as np

from metrics import DAY, HOUR, LENGTH, parse
from prefix import HEADER, sha
from regime_audit import (FIELDS, STEPS, Cascade, Stream, glucose, hidden, nonce, quantize,
                          readings, sequential)
from regime_feedback import SIZE, START, parameters
from regime_filter import likelihood, run, summarize


def split(raw):
    parts = raw.split(HEADER)
    if len(parts) != 5 or parts[0]:
        raise ValueError("Expected exactly four standalone TA-10b conditions")
    return [HEADER + part for part in parts[1:]]


def review(values, tenths, days):
    n = len(values)
    if n*10 < DAY*9:
        return "inadequate", tenths
    low = sum(v < 70 for v in values)*100
    very = sum(v < 54 for v in values)*100
    high = sum(v > 180 for v in values)*100
    direction = -1 if low > 4*n or very > n else 1 if high > 25*n and low < n else 0
    if not direction:
        return "stable", tenths
    if days < 2:
        return "blocked", tenths
    if not 7 <= tenths + direction <= 13:
        return "limit", tenths
    return ("up" if direction > 0 else "down"), tenths + direction


def meal_levels(announced, ratio):
    ticks = min(300, quantize(announced/ratio, 20))
    return [(ticks*(8-level)+4)//8/20 for level in range(4)]


def check_pump(row, profile, active, memory):
    if bool(row["temp"]) != bool(row["minutes"]):
        raise ValueError("Inconsistent virtual command")
    if row["temp"]:
        rate = float(row["temp"])
        minutes = int(row["minutes"])
        if (minutes not in (0, 30) or not 0 <= rate <= 4 or
                rate != quantize(rate, 20)/20 or (not minutes and rate)):
            raise ValueError("Command outside the virtual planner")
        active = (rate, minutes // 5) if minutes else None
    if row["rate"] != (active[0] if active else profile["hourly"]) or row["micro"] != 0:
        raise ValueError("Different receipt or unauthorized virtual command")
    nominal = meal_levels(row["reported"], profile["gramsPerUnit"])
    if row["meal"] not in (nominal if memory else nominal[:1]):
        raise ValueError("Unexpected meal effect")
    after = (active[0], active[1]-1) if active and active[1] > 1 else None
    return after, row["meal"] < nominal[0]


def profile_history(rows, d, levels, daily, memory):
    index = {x["tenths"]: x for x in levels}
    profiles = []
    step_since, tenths = -10*DAY, 10
    last_rescue, low, active, reductions = -6, 0, None, 0
    gaps = Stream(nonce(d["subject"], d["seed"]) ^ 0x14341CADE2BB8AB7)
    delay = d["digestion"]/1000 if d["subject"] <= 2 else 1.
    for i, row in enumerate(rows):
        if (not isclose(log(row["peripheral"]), hidden(d, i), abs_tol=1e-12)
                or row["peripheral"] != row["hepatic"] or row["absorption"] != delay):
            raise ValueError(f"{i}: different underlying change")
        g = row["cgm"]
        missed = ((d["signal"] == "scattered" and gaps.draw(1, 100) <= 9) or
                  (d["signal"] == "periodic" and (i+d["gapOffset"]) % HOUR < 2))
        if (g is None) != missed:
            raise ValueError(f"{i}: unexpected coverage")
        event = "none"
        if daily and not i % DAY and i >= 3*DAY:
            observed = [r["cgm"] for r in rows[i-DAY:i] if r["cgm"] is not None]
            event, tenths = review(observed, tenths, (i-step_since)//DAY)
            if event in ("up", "down"):
                step_since = i
        p = index[tenths]
        if row["review"] != event or row["scale"] != p["scale"]:
            raise ValueError(f"{i}: unexpected edit or profile")
        low = low+1 if g is not None and g < 65 else 0
        rescue = low >= 2 and i-last_rescue >= 6
        if row["rescue"] != (15 if rescue else 0):
            raise ValueError(f"{i}: rescue mismatch")
        if rescue:
            last_rescue = i
        active, smaller = check_pump(row, p, active, memory)
        reductions += int(smaller and i >= START)
        profiles.append(p)
    return profiles, reductions


def dynamic_fields(rows, profiles):
    """Same causal timing as the passive study. At t, any change applies to [t, t+1), never to t-1."""
    initial = profiles[0]["hourly"]/HOUR
    applied, scheduled = Cascade(46, 3, initial), Cascade(46, 3, initial)
    fast, slow = Cascade(21, 2), Cascade(61, 2)
    signals = list(readings(rows))
    count, minimum, edits = [], [], []
    features = np.zeros((len(STEPS), len(FIELDS)), dtype=np.int64)
    for position, t in enumerate(STEPS):
        p = profiles[t-1]
        if p != profiles[t-HOUR]:
            raise ValueError("Unexpected mid-hour edit")
        subtotal, cr, isf = p["hourly"]/HOUR, p["gramsPerUnit"], p["sensitivity"]
        basal = sequential([subtotal]*HOUR)
        edits.append(log(p["scale"]/profiles[0]["scale"]))
        used = rows[t-HOUR:t]
        n, low, x, slope = glucose(signals[t-HOUR:t])
        count.append(n)
        minimum.append(low)
        insulin, references, digest, net = [], [], [], []
        for r in used:
            insulin.append(applied.advance(r["total"]))
            references.append(scheduled.advance(subtotal+r["reported"]/cr))
            grams = r["reported"]+r["rescue"]
            carbs = (fast.advance(.46*grams)+slow.advance(.54*grams))/cr
            digest.append(carbs)
            net.append(isf*(subtotal+carbs-insulin[-1]))
        if n < 8:
            continue
        nominal = sequential(r["reported"]/cr for r in used)
        i, ref, balance = sequential(insulin), sequential(references), sequential(net)
        x += [log1p(sequential(r["reported"] for r in used)/30), sequential(r["rescue"] for r in used)/15,
              log1p(sequential(r["total"] for r in used)/basal),
              sequential(r["rate"] for r in used)/HOUR/basal, (sequential(r["meal"] for r in used)-nominal)/(basal+nominal),
              log1p(ref/basal), log1p(i/basal), log1p(sequential(digest)/basal), i/ref-1,
              log1p(sequential(applied.stock)/basal), log1p(sequential(fast.stock+slow.stock)/(cr*basal)),
              balance/50, (slope-balance)/(isf*i), (i-2*sequential(insulin[:6]))/i]
        features[position] = [quantize(min(12, max(-12, v))) for v in x]
    return np.array(count), minimum, features, np.array(edits)


def transfer(old, bias, change, spread, edit, low, rule):
    effect = change + rule["baseline"]*bias - edit
    reduced = max(0., abs(effect) - rule["caution"]*spread)
    proposed = exp((-rule["fall"] if effect < 0 else rule["rise"])*reduced)
    advance = min(0 if low < 94 else .055, max(-.08, proposed-old))
    return min(1. if low < 78 else 1.45, max(.65, old+advance))


def verify_signal(rows, profiles, summary, model, choice):
    count, minima, terms, edits = dynamic_fields(rows, profiles)
    logits = model.apply(terms)
    ratios = likelihood(count[None, :], logits[None, :], model.logPrior, edits[None, :])
    result = summarize(run(choice, count[None, :], ratios, summary["arm"]))
    rule = parameters(summary["index"])
    supplied = bad = 0
    error = 0.
    factor, spread = 1., .15
    for i, row in enumerate(rows):
        if i and i % HOUR == 0:
            k = i//HOUR - 1
            if count[k] < 8:
                bad += 1
                if bad >= 6:
                    supplied = 0
                    factor = 1.
                spread = .22
            else:
                bad = 0
                supplied += 1
                factor, spread = (1., .15) if supplied < 3 else (
                    transfer(factor, result["bias"][0, k], result["change"][0, k], result["sd"][0, k],
                             edits[k], minima[k], rule), max(.06, min(.24, .04+result["sd"][0, k])))
        if i and profiles[i] != profiles[i-1]:
            factor, spread, supplied = 1., .15, 0
        difference = max(abs(row["factor"]-factor), abs(row["uncertainty"]-spread))
        if difference > 1e-9:
            raise ValueError(f"{i}: signal differs by {difference}, factor {factor} vs {row['factor']}")
        error = max(error, difference)
    return error


def outcomes(rows, reduced):
    assessed = rows[START:]
    sensor = [r["cgm"] for r in assessed if r["cgm"] is not None]
    plasma = [r["plasma"] for r in assessed]
    if len(plasma) != SIZE:
        raise ValueError("Incomplete closed-loop outcome")
    result = dict(observed=len(sensor), minSensor=min(sensor), minNadir=min(r["nadir"] for r in assessed),
                  rescues=sum(r["rescue"] > 0 for r in assessed),
                  edits=sum(r["review"] in ("up", "down") for r in assessed),
                  blocked=sum(r["review"] == "blocked" for r in assessed), reductions=reduced)
    for name, sequence in (("sensor", sensor), ("plasma", plasma)):
        result[name+"In"] = sum(70 <= v <= 180 for v in sequence)
        result[name+"Low"] = sum(v < 70 for v in sequence)
        result[name+"VeryLow"] = sum(v < 54 for v in sequence)
    return result


def same_tape(rows):
    keys = ("grams", "reported", "noise", "peripheral", "hepatic", "absorption")
    return sha("\n".join(",".join(str(r[k]) for k in keys)+","+str(r["cgm"] is None) for r in rows).encode())


def check_trace(raw, doc, summary, model, choice):
    rows = parse(raw)
    profiles, reduced = profile_history(rows, doc["design"], doc["profiles"],
                                        summary["review"] == "standard", summary["meal"] == "memory")
    checked = outcomes(rows, reduced)
    if any(summary[k] != value for k, value in checked.items()):
        raise ValueError(f"{summary['subject']}/{summary['seed']}: metrics disagree with independent review")
    error = None
    if summary["arm"] != "control":
        error = verify_signal(rows, profiles, summary, model, choice)
    receipt = dict(subject=summary["subject"], seed=summary["seed"], arm=summary["arm"], index=summary["index"],
                   meal=summary["meal"], review=summary["review"], sha256=sha(raw), stimuli=same_tape(rows),
                   before_review=sha(b"".join(raw.splitlines(keepends=True)[:3*DAY+1])), error=error)
    return receipt, rows
