"""Independent check of every history equivalence class in a reference batch."""
from __future__ import annotations

from collections import Counter
import hashlib
from itertools import product
import json
import math
import os
import subprocess

from metrics import Case, LENGTH, SCENARIOS, START, parse, score

WIDTH = 10
TZ = "Europe/Berlin"
CELLS = tuple(product(SCENARIOS, ("fixed", "standard")))
HEADER = (b"step,cgm,plasma,nadir,peripheral,hepatic,absorption,grams,reported,noise,review,scale,"
          b"rescue,factor,uncertainty,state,temp,minutes,rate,micro,meal,total\n")
OUTPUTS = ("factor", "uncertainty", "state", "temp", "minutes", "rate", "micro", "meal", "total")
RECEIPT = ("rate", "micro", "meal")


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def batch(arm, subject, seed):
    return [Case(arm, subject, seed, scenario, policy) for scenario, policy in CELLS]


def split(data):
    lines = data.splitlines(keepends=True)
    size = LENGTH + 1
    if len(lines) != size * WIDTH or any(lines[i] != HEADER for i in range(0, len(lines), size)):
        raise ValueError("Unexpected count or schema for a ten-case reference batch")
    return [b"".join(lines[i:i+size]) for i in range(0, len(lines), size)]


def virtual_rate(previous, row):
    """Advance the virtual pump independently, including continuation and cancellation."""
    if bool(row["temp"]) != bool(row["minutes"]):
        raise ValueError("Incomplete temporary instruction")
    active = previous
    if row["temp"]:
        rate, minutes = float(row["temp"]), int(row["minutes"])
        if not math.isfinite(rate) or not 0 <= rate <= 4 or minutes % 5 or not 0 <= minutes <= 120:
            raise ValueError("Invalid temporary instruction")
        active = (rate, minutes) if minutes else None
    if active:
        rate, minutes = active
        if row["rate"] != rate:
            raise ValueError("Rate disagrees with active virtual instruction")
        if minutes > 5:
            return rate, minutes - 5
    return None


def audit_history(traces, classes):
    """The subject, profile constructor, clock origin and arm must already be fixed.

    On this nominal matrix the scalar edit factor uniquely determines all other
    fields in BenchProfile for a given subject. Time is identical at equal steps.
    The review itself and the hidden plasma or disturbance are not observations.
    """
    width = len(traces)
    if not width or not classes or any(len(t) != len(classes) for t in traces):
        raise ValueError("Incomplete history")
    parents = [0] * width
    receipts = [None] * width
    active = [None] * width
    counts = Counter()
    for step, expected in enumerate(classes):
        nodes, outputs = {}, {}
        if type(expected) != list or len(expected) != width or any(type(x) != int for x in expected):
            raise ValueError("Malformed membership list")
        for i, trace in enumerate(traces):
            row = trace[step]
            key = (parents[i], step, row["cgm"], row["reported"], row["rescue"], row["meal"],
                   row["scale"], active[i], receipts[i])
            index = nodes.setdefault(key, len(nodes))
            if index != expected[i] or (step < START and index != 0):
                raise ValueError(f"History split/merge mismatch in column {i} at step {step}")
            result = tuple(row[k] for k in OUTPUTS)
            if result != outputs.setdefault(index, result):
                raise ValueError(f"Conflicting outputs for shared history at step {step}")
            parents[i] = index
            receipts[i] = tuple(row[k] for k in RECEIPT)
            active[i] = virtual_rate(active[i], row)
        counts[len(nodes)] += 1
    return counts


def audit(cases, traces, evidence):
    first = cases[0]
    if cases != batch(first.arm, first.subject, first.seed) or len(traces) != WIDTH:
        raise ValueError("Unexpected batch composition")
    document = json.loads(evidence)
    metadata = dict(arm=first.arm, subject=first.subject, seed=first.seed,
                    scenarios=[c.scenario for c in cases], policies=[c.policy for c in cases])
    classes = document.pop("classes")
    claimed = document.pop("calls")
    if document != metadata or type(claimed) != int:
        raise ValueError("Incorrect batch metadata")
    counts = audit_history([parse(data) for data in traces], classes)
    calls = sum(n*size for size, n in counts.items())
    if calls != claimed:
        raise ValueError("Invocation count disagrees with the reconstructed history")
    rows = [score(c, data) for c, data in zip(cases, traces, strict=True)]
    for i in range(0, WIDTH, 2):
        if rows[i]["stimuli"] != rows[i+1]["stimuli"]:
            raise ValueError("Different stimuli across review policies")
    summary = {"arm": first.arm, "subject": first.subject, "seed": first.seed,
               "calls": calls, "saved": LENGTH * WIDTH - calls,
               "steps_by_width": [counts[n] for n in range(1, WIDTH + 1)],
               "evidence_sha256": sha(evidence), "traces": [row["sha256"] for row in rows]}
    return rows, summary


def execute(binary, cases):
    c = cases[0]
    run = subprocess.run([binary, "prefix", c.arm, str(c.subject), str(c.seed)],
                         env={**os.environ, "TZ": TZ}, capture_output=True, timeout=7200)
    if run.returncode:
        raise RuntimeError(f"Prefix failure {run.returncode}: {run.stderr[-500:]!r}")
    return split(run.stdout), run.stderr
