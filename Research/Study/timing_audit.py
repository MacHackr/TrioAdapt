"""TA-09b reconstructs every forecast and every attainable change, before unmasking the five review annotations."""
from __future__ import annotations

from dataclasses import asdict, replace
import json

from cadence import Observer
from metrics import DAY, START, LENGTH, parse
from notice import CONTROLLERS, DIRECTIONS, EARLY, digest, encode, review
from notice_audit import aggregate, handoff
from prefix import HEADER
from review_bound import HORIZONS, DOWN, UP, possibilities

POLICIES = ("bound", "hybrid")
MASKS = tuple("mask_"+str(h) for h in HORIZONS)
EXTRA = ("early_edit", "late_edit", "early_idle", "late_idle", "unexpected_up", "unexpected_down",
         "advance_extra", *(f"lead_{h}" for h in HORIZONS))


def appointment(models, mode, day, locked, tape):
    if mode not in POLICIES or type(day) is not int or not 1 <= day <= 5 or len(tape) != DAY:
        raise ValueError("Invalid scheduling input")
    proposal = dict(number=day, mode=mode, locked=locked)
    invitation = "omitted"
    if mode == "hybrid":
        prior, invitation = handoff(models, "notice", day, locked, tape)
        proposal["prior"] = prior
    mask = possibilities(tape[:-2], 10, locked)
    if invitation == "omitted" and mask:
        invitation = "short"
    return dict(proposal=proposal, directions=mask, invitation=invitation)


def grid(tape, locked):
    """The feasibility calculation receives only the prefix, its tests are allowed to construct witnesses."""
    flags = {}
    for h in HORIZONS:
        r = h//5
        prefix = tape[:DAY-r]
        mask = possibilities(prefix, h, locked)
        down = review(prefix + [39]*r, locked, 10) == "down"
        up = review(prefix + [400]*r, locked, 10) == "up"
        if mask != (DOWN*down + UP*up):
            raise ValueError("No matching witness for at least one reachable direction")
        flags["mask_"+str(h)] = mask
    return flags


def verify_event(item):
    mode = item["policy"]
    masks = [item[k] for k in MASKS]
    # Nested continuations imply nested sets even when some intermediate observations are missing.
    possible = {"down": DOWN, "up": UP}.get(item["potential"], 0)
    if (mode not in POLICIES or not 1 <= item["day"] <= 5 or item["locked"] not in (0, 1)
            or any(x not in (0, 1, 2, 3) for x in masks) or (item["locked"] and any(masks))
            or any(b & ~a for a, b in zip(masks, masks[1:])) or masks[-1] != possible):
        raise ValueError("Non-nested bound, wrong lock or wrong final direction")
    if item["potential"] not in ("stable", "inadequate", "limit", "blocked", *DIRECTIONS):
        raise ValueError("Nonexistent daily event")
    if item["early"] not in (0, 1) or item["early"] and (mode != "hybrid" or item["locked"]):
        raise ValueError("Impossible early request")
    expected = "advance" if item["early"] else "short" if item["mask_10"] else "omitted"
    offered = expected != "omitted"
    if (item["invitation"] != expected or item["invited"] != int(offered) or item["missed"] != 0
            or item["actual"] != (item["potential"] if offered else "none") or (possible and not offered)):
        raise ValueError("Incorrect decision or omitted permissible change")


def counts(events):
    if len(events) != 5:
        raise ValueError("A full course needs five review records")
    previous = False
    for event in events:
        verify_event(event)
        if bool(event["locked"]) != previous:
            raise ValueError("Wrong cooldown progression")
        previous = event["actual"] in DIRECTIONS
    totals = aggregate(events)
    details = dict(early_edit=sum(r["invitation"] == "advance" and r["actual"] in DIRECTIONS for r in events),
                   late_edit=sum(r["invitation"] == "short" and r["actual"] in DIRECTIONS for r in events),
                   early_idle=sum(r["invitation"] == "advance" and r["actual"] not in DIRECTIONS for r in events),
                   late_idle=sum(r["invitation"] == "short" and r["actual"] not in DIRECTIONS for r in events),
                   unexpected_up=sum(not r["early"] and r["actual"] == "up" for r in events),
                   unexpected_down=sum(not r["early"] and r["actual"] == "down" for r in events),
                   advance_extra=sum(bool(r["early"]) and not r["mask_10"] for r in events),
                   **{"lead_"+str(h): sum(bool(r["mask_"+str(h)]) for r in events) for h in HORIZONS})
    if (tuple(details) != EXTRA or totals["missed"] or totals["actionable"] != details["lead_0"]
            or totals["invited"] != details["lead_10"] + details["advance_extra"]
            or details["early_edit"] + details["late_edit"] != totals["actionable"]
            or details["early_idle"] + details["late_idle"] != totals["without_edit"]
            or details["unexpected_up"] + details["unexpected_down"] != details["late_edit"]):
        raise ValueError("Failed to reconcile cost, lead time and changes")
    return {**totals, **details}


def canonical(data, events):
    """Normalize only the five event strings after checking actual decisions. Keep every other byte."""
    lines = data.splitlines(keepends=True)
    if lines[0] != HEADER or len(lines) != LENGTH+1 or [x["day"] for x in events] != list(range(1, 6)):
        raise ValueError("Wrong daily reference shape")
    position = HEADER.split(b",").index(b"review")
    for record in events:
        index = 1 + START + record["day"]*DAY
        fields = lines[index].split(b",")
        if (fields[position] != record["actual"].encode() or
                record["potential"] in DIRECTIONS and record["actual"] != record["potential"]):
            raise ValueError("Cannot restore an unverified or missed event")
        fields[position] = record["potential"].encode()
        lines[index] = b",".join(fields)
    return b"".join(lines)


def reconstruct(models, case, rows, signals):
    if case.policy not in POLICIES or len(signals) != 5:
        raise ValueError("Expected five annotated decisions")
    state, events = Observer(), []
    for i, row in enumerate(rows):
        actual = "none"
        if i > START and (i-START) % DAY == 0:
            past, day = rows[i-DAY:i], (i-START)//DAY
            locked = state.last is not None and i-state.last < 2*DAY
            tape = [r["cgm"] for r in past]
            decision = appointment(models, case.policy, day, locked, tape)
            offered = decision["invitation"] != "omitted"
            updated, potential, _ = state.inspect(i, past)
            if offered:
                state, actual = updated, potential
            info = dict(decision=decision, potential=potential, actual=actual)
            if encode(info) != encode(signals[day-1]):
                raise ValueError(f"{case.key}/{day}: altered planning or review")
            early = decision["proposal"].get("prior")
            item = dict(**asdict(case), day=day, locked=int(locked), early=int(decision["invitation"] == "advance"),
                        up=early["up"] if early else "", down=early["down"] if early else "",
                        invitation=decision["invitation"], invited=int(offered), potential=potential, actual=actual,
                        missed=int(potential in DIRECTIONS and not offered), **grid(tape, locked))
            verify_event(item)
            events.append(item)
        if row["review"] != actual or row["scale"] != state.tenths / 10:
            raise ValueError(f"Different review or scale at {i}")
    return events


def audit(models, source, data, evidence, reference):
    meta = json.loads(evidence)
    traces = meta.pop("traces")
    split = data.split(HEADER)
    if (source.policy != "standard" or source.arm not in CONTROLLERS or split[0]
            or len(split) != 3 or len(traces) != 2
            or meta != dict(subject=source.subject, seed=source.seed, scenario=source.scenario, controller=source.arm)):
        raise ValueError("Wrong trial identity, framing or number of arms")
    results, logs = [], []
    for mode, body, signal in zip(POLICIES, split[1:], traces, strict=True):
        case = replace(source, policy=mode)
        if set(signal) != {"plan", "reviews"} or signal["plan"] != mode:
            raise ValueError("Mismatched timing controls")
        raw = HEADER+body
        events = reconstruct(models, case, parse(raw), signal["reviews"])
        calculated = counts(events)
        restored = digest(canonical(raw, events))
        if restored != reference["sha256"] or calculated["actionable"] != int(reference["edits"]):
            raise ValueError(f"{case.key}: any difference from daily feedback is fatal")
        results.append(dict(**asdict(case), sha256=digest(raw), daily_sha256=restored, **calculated))
        logs.extend(events)
    for plain, early in zip(logs[:5], logs[5:], strict=True):
        if any(plain[k] != early[k] for k in ("day", "potential", "locked", *MASKS)):
            raise ValueError("Final opportunities or reachability differ between plans")
    return results, logs
