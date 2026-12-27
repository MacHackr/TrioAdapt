"""TA-25c. Bind every reused feedback history to calendar events, sensor counts and full-day fingerprints."""
from __future__ import annotations

from dataclasses import dataclass

from inference import HASH, check_row
from metrics import DAY, LENGTH, START, Case, score
from necessity import loss_vector
from review_bounds import GRID, STANDARD, Trace, archived, days, identify, trace
from rule_build import digest
from stable_bounds import require


@dataclass(frozen=True)
class Path:
    case: Case
    source: str
    daily: Trace
    row: dict
    blocks: tuple[str, ...]

    @property
    def effects(self):
        return loss_vector(self.row)


def path(case, source, row, blocks):
    require(len(blocks) == 7 and all(HASH.fullmatch(x) for x in blocks), "Expected warmup and six day hashes")
    if source in ("fixed", "standard"):
        require(case.policy == source, "Mislabeled controller history")
        actual = archived(row, source)
    else:
        rules = [r for r in GRID if r.key == source]
        require(len(rules) == 1 and case.policy == "standard", "Not an alternative daily rule")
        actual = trace(days(loss_vector(row)), rules[0])
    require(row["edits"] == actual.executed.bit_count(), "Wrong number of executed changes")
    for event in ("up", "down", "blocked", "stable", "inadequate", "limit"):
        require(actual.events.count(event) == row["reviews_"+event], "Inconsistent review count")
    return Path(case, source, actual, row, tuple(blocks))


def fingerprint(raw, daily):
    # Compare every exported field except the review label. An unexecuted offer
    # can change that label but must not change profile scale or any other value.
    header, *lines = raw.splitlines()
    fields = header.split(b",")
    require(len(set(fields)) == len(fields) and len(lines) == LENGTH, "Invalid physical trace")
    event = fields.index(b"review")
    scale_at = fields.index(b"scale")
    normalized = []
    tenths = 10
    for step, line in enumerate(lines):
        values = line.split(b",")
        require(len(values) == len(fields), "Malformed unquoted export")
        expected = "none"
        if step > START and step % DAY == 0:
            i = (step-START)//DAY - 1
            expected = daily.events[i]
            tenths += {"+": 1, "-": -1, ".": 0}[daily.actions[i]]
        require(values[event] == expected.encode() and float(values[scale_at]) == tenths/10,
                f"Wrong review or scale at {step}")
        values[event] = b""
        normalized.append(b",".join(values))
    cuts = (0, *range(START, LENGTH+1, DAY))
    return tuple(digest(b"\n".join(normalized[a:b])) for a, b in zip(cuts[:-1], cuts[1:], strict=True))


def read_original(record, raw=None, blocks=None):
    case, row = check_row(record.fields)
    require(case == record.case and case.arm in ("adapt", "trio"), "Missing original identity")
    require((raw is None) != (blocks is None), "Use either direct or recorded day evidence")
    if raw is not None:
        measured = score(case, raw)
        text = {k: "" if v is None else str(v) for k, v in measured.items()}
        require(text == record.fields, "Original raw and complete summary differ")
        blocks = fingerprint(raw, archived(row, case.policy))
    return path(case, case.policy, row, blocks)


def read_extra(case, rule, raw):
    require(case.policy == "standard" and rule in GRID and rule != STANDARD, "Not an additional daily trial")
    measured = score(case, raw)
    identity, row = check_row({k: "" if v is None else str(v) for k, v in measured.items()})
    require(identity == case, "Changed case")
    return path(case, rule.key, row, fingerprint(raw, trace(days(loss_vector(row)), rule)))


def equivalent(a, b):
    # The first day always precedes any edit. One matching edit adds one identical day.
    left, right = a.case, b.case
    require((left.arm, left.subject, left.seed, left.scenario, left.option)
            == (right.arm, right.subject, right.seed, right.scenario, right.option), "Different case")
    require(a.row["stimuli"] == b.row["stimuli"], "Different exogenous histories")
    same = 0
    for l, r in zip(a.daily.actions, b.daily.actions, strict=True):
        if l != r:
            break
        same += 1
    require(a.blocks[:same+2] == b.blocks[:same+2], "Different traces before a profile change")
    require(a.daily.daily[:same+1] == b.daily.daily[:same+1], "Different glucose before a change")
    if same == 5:
        require(a.effects == b.effects, "Different outcomes despite identical history")


def selected(known, rule):
    # There is no need to continue an old trajectory after even one differing action.
    initial = identify([item.daily for item in known], rule)
    if not initial.complete:
        return None, initial
    chosen = next(item for item in known if item.daily.actions == initial.actions)
    decisions = trace(chosen.daily.daily, rule)
    initial.verify(decisions)
    require(decisions.actions == chosen.daily.actions, "Rule disagrees with proposed full history")
    return chosen, decisions


def complete(initial, acquire):
    require([p.source for p in initial] == ["standard", "fixed"], "Missing original pair")
    known = list(initial)
    equivalent(*known)
    proof, runs = {}, []
    for rule in GRID:
        chosen, info = selected(known, rule)
        if chosen is None:
            extra = acquire(rule)
            require(extra.source == rule.key, "Unexpected fallback rule")
            info.verify(extra.daily)
            for other in known:
                equivalent(extra, other)
                require(extra.daily.actions != other.daily.actions, "Repeated extra trajectory")
            known.append(extra)
            runs.append(extra)
            chosen, info = selected(known, rule)
            require(chosen is extra, "New simulation does not resolve its own rule")
        # A separate second pass through the original two archives preserves TA-23's limits.
        limit = identify((initial[0].daily, initial[1].daily), rule)
        limit.verify(info)
        proof[rule] = chosen, info
    require(proof[STANDARD][0] is initial[0], "Did not recover the standard launch")
    for rule in reversed(GRID):
        other, decisions = selected(list(reversed(known)), rule)
        earlier, first = proof[rule]
        require(other is not None and decisions == first and earlier.effects == other.effects,
                "Dependence on lookup or insertion order")
    return proof, runs
