"""Independent TA-14 audit. Read only a prefix for an invitation, then check the next two readings and the outcome."""
from __future__ import annotations

from itertools import product
import json
from math import isclose, isfinite, pi, sin

from cadence import Observer
from deferral import (CODES, COUNTS, FEATURES, LATER, POLICIES, TOTAL, ZONE, check_counts, counts,
                      decide, label)
from metrics import Case, DAY, HOUR, LENGTH, START, parse
from necessity import partition
from offset_check import stimuli
from prefix import HEADER, sha
from regime_check import check_pump
from schedule_check import CLOCKS, exposure, losses, materialize

DAYS = tuple(f"d{d}_{k}" for d in range(1, 7) for k in ZONE[:3])
DIGESTS = ("stimuli", "sha256", "numerical_sha256", "before_sha256")
COLUMNS = ("group", "model", "subject", "seed", "scenario", "controller", "policy",
           "opportunity", "deferred", "directions", "offered", "executed", "potential", "actual",
           "edits", "score", *FEATURES, *COUNTS, *(LATER+k for k in COUNTS), *DAYS, *DIGESTS)


def need(scenario, t):
    if t < 0:
        return 1.
    if scenario == "reverse":
        return 1.25 if t < 3*DAY else .75
    if scenario.startswith("ramp"):
        direction = 1 if scenario == "rampUp" else -1
        return 1 + .25 * direction * min(1., t/(3*DAY))
    if ((scenario.startswith("pulse") and t >= DAY) or (scenario == "briefUp" and t >= 6*HOUR)):
        return 1.
    return dict(up=1.25, down=.75, strongUp=1.4, strongDown=.6, pulseUp=1.25, pulseDown=.75,
                mildUp=1.12, briefUp=1.25).get(scenario, 1.)


def validate_tape(task, rows):
    phase, _ = task.phase_initial()
    source = stimuli(task.subject, phase*5, task.seed)
    for i, (r, (meal, stated, disturbance)) in enumerate(zip(rows, source, strict=True)):
        t = i - START
        local = t % DAY
        missing = False
        if t >= 0:
            if task.scenario == "bias" and t < 2*DAY:
                disturbance += 25
            if task.scenario == "compression" and 30 <= local < 39:
                disturbance -= 55*sin((local-29)*pi/10)
            if task.scenario == "gap":
                missing = 5*HOUR <= local < 9*HOUR
            if task.scenario == "unannounced" and 148 <= (local+phase) % DAY <= 164:
                stated = 0
        if (r["grams"] != meal or r["reported"] != stated or (r["cgm"] is None) != missing
                or not isclose(r["noise"], disturbance, rel_tol=1e-12, abs_tol=1e-11)):
            raise ValueError(f"{task.key}/{i}: inconsistent external stimulus")
        if r["peripheral"] != need(task.scenario, t) or r["hepatic"] != r["peripheral"] or r["absorption"] != 1.:
            raise ValueError(f"{task.key}/{i}: unexpected model change")


def metadata(task, evidence):
    doc = json.loads(evidence)
    runs = doc.pop("runs")
    by_scale = doc.pop("profiles")
    phase, initial = task.phase_initial()
    expected = dict(stage=task.stage, subject=task.subject, seed=task.seed, scenario=task.scenario,
                    adaptive=329, combined=477, memory=5)
    if phase is not None:
        expected.update(phase=phase, initial=initial)
    if doc != expected:
        raise ValueError(f"{task.key}: unexpected design or controller archive")
    profiles = {}
    for p, k in zip(by_scale, range(7, 14), strict=True):
        if (set(p) != {"tenths", "hourly", "sensitivity", "gramsPerUnit", "scale"} or p["tenths"] != k
                or p["scale"] != (k/10)*(initial or 1) or p["hourly"] > 4
                or any(not isfinite(x) or x <= 0 for x in p.values())):
            raise ValueError("Invalid generated profile")
        profiles[k] = p
    if [(r["controller"], r["policy"]) for r in runs] != list(product(task.controllers, task.policies)):
        raise ValueError("Wrong number or order of branches")
    return profiles, runs


def review(rows, policy, evidence, model):
    if set(evidence) != {"controller", "policy", "reviews"} or evidence["policy"] != policy:
        raise ValueError("Wrong review manifest")
    daily = Observer()
    opportunity = deferred = offered = executed = 0
    directions = potential = actual = ""
    inputs, score = [None]*len(FEATURES), None
    clock = {}
    for i, (t, record) in enumerate(zip(CLOCKS, evidence["reviews"], strict=True)):
        locked = daily.last == t-DAY
        prefix = [r["cgm"] for r in rows[t-DAY:t-2]]
        decision = decide(policy, i+1, prefix, locked, bool(opportunity), model if policy == "learned" else None)
        if "features" in decision:
            inputs = decision["features"]
            opportunity = i+1
            score = decision.get("score")
        if decision["deferred"]:
            deferred += 1
        directions += str(decision["directions"])
        after, event, _ = daily.inspect(t, rows[t-DAY:t])
        if decision["scheduled"]:
            daily = after
            offered |= 1 << i
            change = event
        else:
            change = "none"
            if event == "down" or (event == "up" and not decision["deferred"]):
                raise ValueError("Lost a mandatory synthetic appointment")
        if change in ("up", "down"):
            executed |= 1 << i
        clock[t] = change, daily.tenths
        potential += CODES[event]
        actual += CODES[change]
        expected = dict(decision=decision, potential=event, actual=change)
        if record != expected:
            raise ValueError(f"Different information, event or invitation at review {i+1}: {record} vs {expected}")
    summary = dict(opportunity=opportunity, deferred=deferred, directions=directions, offered=offered, executed=executed,
                   potential=potential, actual=actual, edits=executed.bit_count(), score=score,
                   **dict(zip(FEATURES, inputs, strict=True)))
    return summary, clock


def deliveries(rows, clock, profiles, memory):
    tenths = 10
    last, low, active = -6, 0, None
    for t, r in enumerate(rows):
        event, tenths = clock.get(t, ("none", tenths))
        current = profiles[tenths]
        if (r["review"], r["scale"]) != (event, current["scale"]):
            raise ValueError(f"{t}: observed review or starting profile differs")
        active, _ = check_pump(r, current, active, memory)
        low = low + 1 if (r["cgm"] or 400) < 65 else 0
        ready = low >= 2 and t-last >= 6
        if r["rescue"] != (15 if ready else 0):
            raise ValueError(f"{t}: different virtual rescue")
        if ready:
            low, last = 0, t


def trajectory(task, meta, blob, profiles, model, prior):
    controller, policy = meta["controller"], meta["policy"]
    rows = parse(blob)
    summary, clock = review(rows, policy, meta, model)
    deliveries(rows, clock, profiles, controller == "memory")
    stimulus = exposure(rows)
    full = sha(blob)
    if prior is not None:
        earlier, classes = prior
        case = Case(controller, task.subject, task.seed, task.scenario, "fixed")
        ordinary = Case(controller, task.subject, task.seed, task.scenario, "standard")
        evidence = partition(classes[case])[summary["offered"]]
        if (evidence.executed != summary["executed"] or evidence.loss != losses(rows)
                or stimulus != earlier[case]["stimuli"] or (policy == "daily" and full != earlier[ordinary]["sha256"])):
            raise ValueError(f"{case.key}/{policy}: difference from the earlier TA-12 trajectory")
    elif controller == "adapt" and policy == "daily":
        validate_tape(task, rows)
    # Normalize only the five review annotations. Changes in even one other serialized byte remain visible.
    numerical = materialize(blob.splitlines(keepends=True), ("none",)*5)
    d = summary["opportunity"]
    before = START + d*DAY if d else LENGTH
    past = b"".join(numerical.splitlines(keepends=True)[:before+1])
    follow = counts(rows[before:before+DAY]) if d else dict.fromkeys(COUNTS)
    days = [counts(rows[t:t+DAY]) for t in range(START, LENGTH, DAY)]
    daily = [part[k] for part in days for k in ZONE[:3]]
    row = dict(group=task.group, model=task.model, subject=task.subject, seed=task.seed, scenario=task.scenario,
               controller=controller, policy=policy, **summary, **counts(rows[START:]),
               **{LATER+k: v for k, v in follow.items()}, **dict(zip(DAYS, daily, strict=True)),
               stimuli=stimulus, sha256=full, numerical_sha256=sha(numerical), before_sha256=sha(past))
    if tuple(row) != COLUMNS:
        raise ValueError("Unexpected trajectory schema")
    return row


def verify_pair(rows):
    if tuple(rows) not in (POLICIES[:2], POLICIES):
        raise ValueError("Missing or repeated intervention")
    daily, first = rows["daily"], rows["first"]
    day = daily["opportunity"]
    if len({tuple(r[k] for k in ("opportunity", *FEATURES, "before_sha256", "stimuli")) for r in rows.values()}) != 1:
        raise ValueError("The pair has different information before the choice")
    if daily["offered"] != 31 or daily["deferred"] or first["deferred"] != int(bool(day)):
        raise ValueError("Wrong pair of full interventions")
    if day and first["potential"][:day] != daily["potential"][:day]:
        raise ValueError("Different event at the first opportunity")
    if not day or daily["actual"][day-1] != "+":
        if daily["numerical_sha256"] != first["numerical_sha256"]:
            raise ValueError("Numerical impact without omission of a real change")
    if "learned" in rows:
        bound, learned = rows["bound"], rows["learned"]
        if (bound["numerical_sha256"] != daily["numerical_sha256"]
                or bound["executed"] != daily["executed"] or bound["potential"] != daily["potential"]):
            raise ValueError("TA-09b did not preserve the complete daily numerical trajectory")
        witness = first if learned["deferred"] else bound
        for key in COLUMNS:
            if key not in ("policy", "score") and witness[key] != learned[key]:
                raise ValueError(f"Frozen feedback differs from its prespecified witness at {key}")
    return label(daily, first)


def inspect(task, raw, evidence, model, prior):
    if (model is not None) != ("learned" in task.policies) or (task.stage == "repeat") != (prior is not None):
        raise ValueError("Wrong study stage")
    profiles, runs = metadata(task, evidence)
    parts = raw.split(HEADER)
    if parts[0] or len(parts) != len(runs)+1:
        raise ValueError("Missing or repeated CSV block")
    output = [trajectory(task, run, HEADER+part, profiles, model, prior)
              for run, part in zip(runs, parts[1:], strict=True)]
    if len({r["stimuli"] for r in output}) != 1:
        raise ValueError("Different exogenous inputs")
    for arm in task.controllers:
        verify_pair({r["policy"]: r for r in output if r["controller"] == arm})
    return output
