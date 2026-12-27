"""TA-11: independently reconstruct physiology initialization, profile, disturbances and estimation errors."""
from __future__ import annotations

from dataclasses import asdict
from functools import lru_cache
from math import cos, isclose, log, pi, sqrt
from pathlib import Path
import re

import numpy as np

from meal_decisions import nearest, resting
from metrics import DAY, HOUR, LENGTH, START
from regime_audit import MASK, Stream
from regime_check import dynamic_fields, verify_signal
from regime_filter import likelihood, run, summarize
from regime_select import SWIFT

GENERATED = SWIFT/"Generated/OffsetProfiles.swift"
CLOCKS = {401: 95, 402: 445, 403: 830, 404: 1195}
MULTIPLIER = {9300: 1., 9301: .85, 9302: 1.15}
ARMS = ("adapt", "ablation", "combined", "memory", "regime", "regimeMemory", "regimeZero", "regimeMemoryZero")
READINGS = (0, 6, 12, 24, 48, 72, 120, 143)


def unrounded(subject, path=GENERATED):
    text = Path(path).read_text()
    matches = re.findall(rf"Self\({subject}, ([0-9., ]+)\)", text)
    if len(matches) != 1:
        raise ValueError("Unexpected physiology template")
    values = tuple(map(float, matches[0].split(", ")))
    if len(values) != 8 or values[7] != 1.:
        raise ValueError("Unexpected initial profile in synthetic template")
    return resting(*values[:4])


def grid(steady, condition):
    rate = nearest(20*(steady*MULTIPLIER[condition]))/20
    if not 0 < rate <= 4:
        raise ValueError("Outside virtual pump range")
    nominal = rate*24*2.15
    output = {}
    for number in range(7, 14):
        scale = number/10
        output[number] = dict(tenths=number, scale=scale, hourly=nearest(20*(rate*scale))/20,
                              sensitivity=nearest(nearest(1800/nominal)/scale*100)/100,
                              gramsPerUnit=nearest(nearest(450/nominal)/scale*100)/100)
    return output


def metadata(doc, case, response):
    steady = unrounded(case.subject)
    levels = grid(steady, case.seed)
    actual = doc.pop("steady")
    if not isclose(steady, actual, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError("Unrounded fasting requirement differs from quadratic solution")
    if doc != dict(subject=case.subject, condition=case.seed, tape=9300, minutes=CLOCKS[case.subject],
                   scenario=case.scenario, policy=case.policy, arms=list(ARMS), multiplier=MULTIPLIER[case.seed],
                   response=response, filter=31, meal=5, profiles=list(levels.values())):
        raise ValueError("Different intervention or profile grid")
    return steady, levels


@lru_cache(maxsize=24)
def stimuli(subject, minute, seed=9300):
    """Match the Swift 53-bit draws, normal pairs and rotation without accessing simulated observations."""
    source = Stream(seed ^ (subject*0xD1B54A32D192ED03))
    def uniform():
        return ((source.draw(0, MASK) >> 11)+.5)/(2**53)
    def normal():
        return sqrt(-2*log(uniform()))*cos(2*pi*uniform())
    meals = [(0, 0)]*LENGTH
    for start in range(0, LENGTH, DAY):
        for slot, standard in ((90, 43), (156, 63), (228, 70)):
            t = start+(slot+int(uniform()*17)-8-minute//5) % DAY
            amount = nearest(standard*(.65+.70*uniform()))
            reporting = nearest(amount*min(1.3, max(.7, 1+.12*normal())))
            meals[t] = amount, reporting
    offset = 2*normal()
    residual = 6*normal()
    tape = []
    for amount, declared in meals:
        residual = .84*residual + 6*sqrt(1-.84*.84)*normal()
        tape.append((amount, declared, residual+offset))
    return tuple(tape)


def need(scenario, t):
    if t < START or scenario == "stable" or (scenario.startswith("pulse") and t >= START+DAY):
        return 1.
    return {"pulseUp": 1.25, "pulseDown": .75, "up": 1.25, "down": .75}[scenario]


def validate_tape(case, rows, minute=None, seed=9300):
    tape = stimuli(case.subject, CLOCKS[case.subject] if minute is None else minute, seed)
    for i, (row, (meal, stated, disturbance)) in enumerate(zip(rows, tape, strict=True)):
        if (row["grams"] != meal or row["reported"] != stated or row["cgm"] is None
                or not isclose(row["noise"], disturbance, rel_tol=1e-12, abs_tol=1e-11)):
            raise ValueError(f"{case.key}/{i}: inconsistent external stimulus")
        if (row["peripheral"] != need(case.scenario, i) or row["hepatic"] != row["peripheral"]
                or row["absorption"] != 1.):
            raise ValueError(f"{case.key}/{i}: unpaired model change")


def filter_checks(case, rows, history, steady, classifier, choice, index):
    if case.arm not in ARMS[4:]:
        return None, []
    method = "zero" if case.arm.endswith("Zero") else "joint"
    error = verify_signal(rows, history, dict(arm=method, index=index), classifier, choice)
    if case.policy != "fixed":
        return error, []
    count, _, x, edits = dynamic_fields(rows, history)
    if np.any(edits != 0):
        raise ValueError("A fixed trace changed its reference setting")
    logits = classifier.apply(x)
    scores = likelihood(count[None, :], logits[None, :], classifier.logPrior, edits[None, :])
    result = summarize(run(choice, count[None, :], scores, method))
    base = log(steady/history[0]["hourly"])
    records = []
    for elapsed in READINGS:
        # All ten runs have the same pre-change history. Retain it once per condition and method.
        if not elapsed and case.scenario != "stable":
            continue
        t = START+elapsed*HOUR
        k = t//HOUR-1
        z = log(rows[t-1]["peripheral"])
        bias = float(result["bias"][0, k])
        change = float(result["change"][0, k])
        predicted = bias+change
        records.append(dict(**asdict(case), elapsed=elapsed, target_bias=base, target_change=z,
                            bias=bias, change=change, spread=float(result["sd"][0, k]),
                            bias_error=bias-base, change_error=change-z, total_error=predicted-(base+z)))
    return error, records
