"""TA-12b independent reconstruction of skipped reviews and identical closed-loop outcomes."""
from __future__ import annotations

from dataclasses import dataclass, replace
import json
from math import isfinite

from cadence import Observer
from metrics import DAY, LENGTH, START, parse
from necessity import Branch, FULL, MASKS, loss_vector, partition
from prefix import HEADER, sha
from regime_check import check_pump

CLOCKS = tuple(START+i*DAY for i in range(1, 6))
FIVE = dict(none="-", up="+", down="d", limit="l", blocked="b", stable="s")
ZONES = ("outside", "low", "veryLow")
COUNTS = (*ZONES, *("plasma_"+k for k in ZONES), "rescues",
          *(f"d{d}_{k}" for d in range(1, 7) for k in ZONES))


def losses(rows):
    if len(rows) != LENGTH or any(r["cgm"] is None for r in rows):
        raise ValueError("A complete trajectory is required")
    def zones(key, start, end):
        outside = low = severe = 0
        for row in rows[start:end]:
            value = row[key]
            outside += int(value < 70 or value > 180)
            low += int(value < 70)
            severe += int(value < 54)
        return outside, low, severe
    rescues = sum(r["rescue"] > 0 for r in rows[START:])
    days = [zones("cgm", start, start+DAY) for start in range(START, LENGTH, DAY)]
    return (*zones("cgm", START, LENGTH), *zones("plasma", START, LENGTH), rescues, *(v for d in days for v in d))


def exposure(rows):
    drive = ("peripheral", "hepatic", "absorption", "grams", "reported", "noise")
    tape = "".join(repr(tuple(r[k] for k in drive) + (r["cgm"] is None,)) for r in rows)
    return sha(tape.encode())


def events(rows, mask):
    """The observer consumes only the preceding day and the state resulting from offered edits."""
    state = Observer()
    potential = actual = 0
    proposed, used, levels = [], [], []
    for i, t in enumerate(CLOCKS):
        after, event, _ = state.inspect(t, rows[t-DAY:t])
        if event not in FIVE or event == "none":
            raise ValueError("Unexpected review input")
        proposed.append(event)
        if event in ("up", "down"):
            potential |= 1 << i
        if mask & (1 << i):
            state = after
            used.append(event)
            if event in ("up", "down"):
                actual |= 1 << i
        else:
            used.append("none")
        levels.append(state.tenths)
    return potential, actual, tuple(proposed), tuple(used), tuple(levels)


def validate(case, rows, profiles, used, levels):
    active = None
    age = 6
    low = 0
    clock = dict(zip(CLOCKS, zip(used, levels, strict=True), strict=True))
    tenths = 10
    memory = case.arm in ("regimeMemory", "memory")
    for t, r in enumerate(rows):
        if r["cgm"] is None:
            raise ValueError("Unexpected missing data")
        event, tenths = clock.get(t, ("none", tenths))
        if (r["review"], r["scale"]) != (event, tenths/10):
            raise ValueError(f"{t}: observed edit or scale differs")
        active, _ = check_pump(r, profiles[tenths], active, memory)
        low = low + 1 if r["cgm"] < 65 else 0
        ready = low >= 2 and age >= 6
        if r["rescue"] != (15 if ready else 0):
            raise ValueError(f"{t}: rescue rule violated")
        if ready:
            low, age = 0, 0
        age += 1


def materialize(lines, offered):
    """Change only the report of a review with no effect in this equivalence class."""
    revised = list(lines)
    for t, decision in zip(CLOCKS, offered, strict=True):
        fields = lines[t+1].split(b",")
        fields[10] = decision.encode("ascii")
        revised[t+1] = b",".join(fields)
    return b"".join(revised)


@dataclass
class Outcome:
    branch: Branch
    raw: bytes
    stimulus: str
    proposals: tuple[str, ...]
    labels: dict[int, tuple[str, ...]]

    def render(self, mask):
        return materialize(self.raw.splitlines(keepends=True), self.labels[mask])

    def record(self, case):
        b = self.branch
        return dict(arm=case.arm, subject=case.subject, seed=case.seed, scenario=case.scenario,
                    offered=b.offered, possible=b.possible, executed=b.executed,
                    potential="".join(FIVE[v] for v in self.proposals), plans=len(self.labels),
                    sha256=sha(self.raw), stimuli=self.stimulus, **dict(zip(COUNTS, b.loss, strict=True)))


def audit(case, blob, proof, profiles):
    if not blob.startswith(HEADER) or blob.count(b"\n") != LENGTH+1:
        raise ValueError("Malformed trajectory")
    mask = proof["offered"]
    if type(mask) is not int or mask not in MASKS:
        raise ValueError("Unexpected schedule mask")
    rows = parse(blob)
    possible, executed, proposed, used, levels = events(rows, mask)
    branch = Branch(mask, proof["possible"], proof["executed"], losses(rows))
    if (set(proof) != {"offered", "possible", "executed"}
            or branch.possible != possible or branch.executed != executed):
        raise ValueError("Unverified schedule signature")
    validate(case, rows, profiles, used, levels)
    labels = {}
    for member in branch.members():
        p, e, counter, applied, history = events(rows, member)
        if (p, e, counter, history) != (possible, executed, proposed, levels):
            raise ValueError("An ineffective review changed the simulated state")
        labels[member] = applied
    result = Outcome(branch, blob, exposure(rows), proposed, labels)
    if result.render(mask) != blob:
        raise ValueError("Failed to reconstruct original offered reviews")
    return result


def metadata(doc, case, response, direct):
    levels = doc.pop("profiles")
    paths = doc.pop("paths")
    if doc != dict(subject=case.subject, seed=case.seed, scenario=case.scenario, arm=case.arm, response=response,
                   filter=31, meal=5, direct=direct) or not paths:
        raise ValueError("Wrong task or estimator")
    profiles = {}
    for p, k in zip(levels, range(7, 14), strict=True):
        if (set(p) != {"tenths", "hourly", "sensitivity", "gramsPerUnit", "scale"} or p["tenths"] != k
                or p["scale"] != k/10 or p["hourly"] > 4 or any(not isfinite(x) or x <= 0 for x in p.values())):
            raise ValueError("Invalid synthetic profile")
        profiles[k] = p
    if direct and [r["offered"] for r in paths] != list(MASKS):
        raise ValueError("Incomplete direct experiment")
    return profiles, paths


def inspect(case, raw, evidence, response, direct):
    profiles, proofs = metadata(json.loads(evidence), case, response, direct)
    segments = raw.split(HEADER)
    if segments[0] or len(segments) != len(proofs)+1:
        raise ValueError("Missing or repeated CSV block")
    outcomes = [audit(case, HEADER+segment, proof, profiles)
                for segment, proof in zip(segments[1:], proofs, strict=True)]
    if len({r.stimulus for r in outcomes}) != 1:
        raise ValueError("Different external stimuli")
    if not direct:
        partition([r.branch for r in outcomes])
        unseen = set(MASKS)
        for out in outcomes:
            if min(unseen) != out.branch.offered:
                raise ValueError("Inconsistent representative order")
            unseen.difference_update(out.labels)
    return outcomes


def compare_direct(compressed, direct):
    by_mask = {k: entry for entry in compressed for k in entry.labels}
    if set(by_mask) != set(MASKS) or [r.branch.offered for r in direct] != list(MASKS):
        raise ValueError("Incomplete direct control")
    size = 0
    for m, independent in enumerate(direct):
        earlier = by_mask[m]
        if (earlier.render(m) != independent.raw or earlier.proposals != independent.proposals
                or earlier.branch.loss != independent.branch.loss or earlier.labels != independent.labels):
            raise ValueError(f"{m}: direct run differs from the reconstructed schedule")
        size += len(independent.raw)
    return size


def endpoints(case, members, summary):
    indices = {k: e for e in members for k in e.labels}
    if set(indices) != set(MASKS):
        raise ValueError("Incomplete coverage of observed plans")
    receipts = {}
    for policy, k in (("fixed", 0), ("standard", FULL), ("spaced", 10)):
        target = replace(case, policy=policy)
        if policy == "spaced" and target not in summary:
            continue
        row = summary[target]
        member = indices[k]
        digest = sha(member.render(k))
        if (digest != row["sha256"] or member.stimulus != row["stimuli"]
                or member.branch.loss != loss_vector(row) or member.branch.executed.bit_count() != row["edits"]):
            raise ValueError(f"{target.key}: previously recorded outcome is not reproducible")
        receipts[policy] = digest
    return receipts
