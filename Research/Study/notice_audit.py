"""TA-09 independent reconstruction. Preserve the actual course after an omitted 24-hour review."""
from __future__ import annotations

from dataclasses import asdict, replace
import json

from cadence import Observer
from inference import check_row
from metrics import DAY, HOUR, START, LENGTH, exposure, parse, score
from notice import CONTROLLERS, DIRECTIONS, EARLY, digest, encode, insufficient
from notice_model import late_signal, prospective
from prefix import HEADER

PLANS = ("coordination", "primary", "transfer", "validation")
POLICIES = ("daily", "unlocked", "spaced", "notice", "late")
COUNTS = ("opportunities", "invited", "calendar", "advance", "short", "without_edit", "locks",
          "blocked", "omitted_blocked", "actionable", "missed", "missed_up", "missed_down")


def handoff(models, policy, day, locked, tape):
    """The late guard is the only scheduler allowed to see the last 72 values."""
    if policy not in POLICIES or not 1 <= day <= 5 or type(locked) is not bool or len(tape) != DAY:
        raise ValueError("Invalid daily scheduling data")
    early = tape[:EARLY]
    (up, down), predicted = prospective(models, early, locked)
    if policy in ("daily", "spaced", "unlocked"):
        book = policy == "daily" or (policy == "unlocked" and not locked) or (policy == "spaced" and day % 2 == 0)
        reserved = "calendar" if book else "omitted"
    else:
        reserved = "advance" if predicted else "omitted"
    decision = reserved
    if policy == "late" and not locked and reserved == "omitted" and late_signal(tape[EARLY:]):
        decision = "short"
    prior = dict(number=day, plan=policy, locked=locked, insufficient=insufficient(early, EARLY),
                 up=up, down=down, forecast=predicted, advance=reserved)
    return prior, decision


def events(models, case, rows, signals):
    if len(rows) != LENGTH or len(signals) != 5 or case.arm not in CONTROLLERS or case.policy not in POLICIES:
        raise ValueError("Incomplete TA-09 measurement")
    state, records = Observer(), []
    for i, row in enumerate(rows):
        if row["step"] != i:
            raise ValueError("Changed time grid")
        actual = "none"
        if i > START and i % DAY == 0:
            past, following = rows[i-DAY:i], rows[i:i+DAY]
            day = (i - START) // DAY
            locked = state.last is not None and i - state.last < 2*DAY
            reservation, invitation = handoff(models, case.policy, day, locked, [r["cgm"] for r in past])
            updated, potential, direction = state.inspect(i, past)
            attended = invitation != "omitted"
            if attended:
                actual, state = potential, updated
            record = dict(reservation=reservation, invitation=invitation, potential=potential, actual=actual)
            if encode(signals[day-1]) != encode(record):
                raise ValueError(f"{case.key} day {day}: different forecast, scheduling or feedback")
            after = exposure([r["cgm"] for r in following])
            records.append(dict(**asdict(case), day=day, up=reservation["up"], down=reservation["down"],
                                insufficient=int(reservation["insufficient"]), locked=int(locked),
                                forecast=int(reservation["forecast"]), invitation=invitation, invited=int(attended),
                                direction=direction, potential=potential, actual=actual,
                                missed=int(not attended and potential in DIRECTIONS),
                                next_tir=after["tir"], next_tbr70=after["tbr70"], next_tbr54=after["tbr54"],
                                next_rescues=sum(r["rescue"] > 0 for r in following)))
        if actual != row["review"] or state.tenths / 10 != row["scale"]:
            raise ValueError(f"{case.key}: day-level profile decision mismatch at {i}")
    return records


def aggregate(records):
    if [r["day"] for r in records] != [1, 2, 3, 4, 5]:
        raise ValueError("An opportunity is missing or in the wrong order")
    counts = dict(opportunities=5, invited=sum(x["invited"] for x in records),
                  **{kind: sum(x["invitation"] == kind for x in records) for kind in ("calendar", "advance", "short")},
                  without_edit=sum(x["invited"] and x["actual"] not in DIRECTIONS for x in records),
                  locks=sum(x["locked"] for x in records),
                  blocked=sum(x["potential"] == "blocked" for x in records),
                  omitted_blocked=sum(x["potential"] == "blocked" and not x["invited"] for x in records),
                  actionable=sum(x["potential"] in DIRECTIONS for x in records),
                  missed=sum(x["missed"] for x in records),
                  **{"missed_"+kind: sum(x["potential"] == kind and not x["invited"] for x in records)
                     for kind in DIRECTIONS})
    edits = sum(x["actual"] in DIRECTIONS for x in records)
    if (tuple(counts) != COUNTS or counts["invited"] != edits + counts["without_edit"]
            or counts["invited"] != sum(counts[k] for k in ("calendar", "advance", "short"))
            or counts["actionable"] != edits + counts["missed"]
            or counts["missed"] != counts["missed_up"] + counts["missed_down"]):
        raise ValueError("Unreconciled invitation or missed-opportunity counts")
    return counts


def divergence(active, daily, records):
    """Every causal input must match until the first different actual edit, regardless of earlier reviews."""
    first = None
    for i, (a, b) in enumerate(zip(active, daily, strict=True)):
        if any(a[k] != b[k] for k in ("step", "peripheral", "hepatic", "absorption", "grams", "reported", "noise")):
            raise ValueError(f"Different external input at {i}")
        if (a["cgm"] is None) != (b["cgm"] is None):
            raise ValueError("Different availability of measurements")
        if first is not None:
            continue
        if a["scale"] != b["scale"]:
            if (i < START + DAY or i % DAY or not records[(i-START)//DAY-1]["missed"]
                    or any(a[k] != b[k] for k in ("cgm", "plasma", "rescue"))):
                raise ValueError("Changed state before first missed edit")
            first = (i-START)//HOUR
        elif any(a[k] != b[k] for k in a if k != "review"):
            raise ValueError(f"Different history before any missed edit at {i}")
    missed = next((r["day"]*24 for r in records if r["missed"]), None)
    if first != missed:
        raise ValueError("Divergence does not coincide with first omitted eligible action")
    return first


def checked(raw, expected):
    measured = {k: v for k, v in raw.items() if k not in (*COUNTS, "first_divergence_h")}
    offered = int(raw["invited"])
    case, row = check_row(measured, offered=offered)
    counts = {name: int(raw[name]) for name in COUNTS}
    first = int(raw["first_divergence_h"]) if raw["first_divergence_h"] != "" else None
    if (counts != aggregate(expected) or row["edits"] != counts["actionable"]-counts["missed"]
            or first != next((r["day"]*24 for r in expected if r["missed"]), None)):
        raise ValueError("Measured day totals do not match trace totals")
    return case, dict(**row, **counts, first_divergence_h=first)


def audit(models, source, data, evidence, reference, spaced):
    parts = data.split(HEADER)
    meta = json.loads(evidence)
    traces = meta.pop("traces")
    if (parts[0] or len(parts) != 1+len(POLICIES) or len(traces) != len(POLICIES)
            or source.policy != "standard" or source.arm not in CONTROLLERS
            or meta != dict(subject=source.subject, seed=source.seed, scenario=source.scenario, controller=source.arm)):
        raise ValueError("Invalid TA-09 case, framing or number of arms")
    results, logs, daily = [], [], None
    for policy, part, signal in zip(POLICIES, parts[1:], traces, strict=True):
        case = replace(source, policy=policy)
        raw = HEADER+part
        metrics = score(case, raw)
        rows = parse(raw)
        if signal.keys() != {"plan", "reviews"} or signal["plan"] != policy:
            raise ValueError("Unpaired scheduling intervention")
        records = events(models, case, rows, signal["reviews"])
        counts = aggregate(records)
        if metrics["stimuli"] != reference["stimuli"]:
            raise ValueError("The stimulation changed")
        if policy == "daily":
            if digest(raw) != reference["sha256"]:
                raise ValueError("Daily simulation differs from TA-07")
            daily = rows
        if policy == "spaced" and spaced is not None and digest(raw) != spaced["sha256"]:
            raise ValueError("Two-appointment simulation differs from TA-05")
        first = divergence(rows, daily, records)
        if first is not None and policy in ("daily", "unlocked"):
            raise ValueError("Calendar or unlocked control changed a possible edit")
        final = dict(**metrics, **counts, first_divergence_h=first)
        if checked({k: str(v) if v is not None else "" for k, v in final.items()}, records)[0] != case:
            raise ValueError("Case identity mismatch")
        if any(metrics[f"d{r['day']+1}_{m}"] != r["next_"+m] for r in records for m in ("tir", "tbr70", "tbr54")):
            raise ValueError("Next-day data disagree")
        results.append(final)
        logs.extend(records)
    return results, logs
