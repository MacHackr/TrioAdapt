"""Replay checks possible without the private build tree. Full raw reconstruction uses deferral_runner --cache-only."""
from __future__ import annotations

import csv
from dataclasses import dataclass
import json

from deferral import CODES, COUNTS, FEATURES, LATER, PLANS, ZONE, Task, check_counts, tasks
from deferral_check import COLUMNS, DIGESTS, verify_pair
from deferral_runner import FOLDER, INDEX, identity
from inference import HASH
from metrics import DAY
from prefix_controls import signature
from prefix_series import encode

TEXT = {"group", "model", "scenario", "controller", "policy", "directions", "potential", "actual", *DIGESTS}
MAYBE = {"score", *FEATURES, *(LATER+k for k in COUNTS)}


@dataclass(frozen=True)
class Pair:
    task: Task
    controller: str
    daily: dict
    first: dict
    y: int | None
    bound: dict | None = None
    learned: dict | None = None

    @property
    def domain(self):
        return self.task.model, self.controller

    @property
    def opportunity(self):
        return self.daily["opportunity"]

    @property
    def impending(self):
        return bool(self.opportunity and self.daily["actual"][self.opportunity-1] == "+")

    @property
    def inputs(self):
        if not self.opportunity:
            return None
        return tuple(self.daily[k] for k in FEATURES)


def make(task, controller, arms):
    y = verify_pair(arms)
    return Pair(task, controller, arms["daily"], arms["first"], y, arms.get("bound"), arms.get("learned"))


def read(path, fields):
    with path.open(newline="") as src:
        reader = csv.DictReader(src)
        if tuple(reader.fieldnames) != fields:
            raise ValueError(f"{path}: unexpected headings")
        for r in reader:
            if None in r or None in r.values():
                raise ValueError(f"{path}: malformed CSV")
            yield r


def parse_row(values):
    def decode(k, v):
        if k in TEXT:
            return v
        if k in MAYBE and v == "":
            return None
        result = int(v)
        if str(result) != v:
            raise ValueError(f"Noncanonical integer at {k}")
        return result
    return {k: decode(k, v) for k, v in values.items()}


def validate_schedule(r, model):
    d, policy = r["opportunity"], r["policy"]
    a, p, bits = r["actual"], r["potential"], r["directions"]
    if (not 0 <= d <= 4 or len(bits) != 5 or set(bits)-set("0123") or len(a) != 5 or len(p) != 5
            or set(p) - (set(CODES.values()) - {"-"}) or set(a) - set(CODES.values())):
        raise ValueError("Invalid invitation history")
    if d:
        xs = tuple(r[k] for k in FEATURES)
        if bits[d-1] != "2" or xs[0] != 100 or any(type(v) is not int or abs(v) > 100 for v in xs):
            raise ValueError("Invalid eligibility or input")
        if policy == "learned" and model is None:
            raise ValueError("Missing selected rule")
        score = model.score(xs) if policy == "learned" else None
        defer = policy == "first" or (score is not None and score >= model.threshold)
    else:
        if any(r[k] is not None for k in FEATURES):
            raise ValueError("Inputs without opportunity")
        score, defer = None, False
    if r["score"] != score or r["deferred"] != int(defer):
        raise ValueError("Wrong threshold decision")
    offered = executed = 0
    for i, (direction, event, actual) in enumerate(zip(bits, p, a, strict=True)):
        if i and a[i-1] in "+d" and direction != "0":
            raise ValueError("Unlocked too early")
        if ((event == "+" and not int(direction) & 2) or (event == "d" and not int(direction) & 1)):
            raise ValueError("A change violates the exact reachability bound")
        show = policy == "daily" or (direction != "0" and not (i+1 == d and defer))
        if actual != (event if show else "-"):
            raise ValueError("Different appointment from the selected branch")
        offered |= int(show) << i
        executed |= int(actual in "+d") << i
    if (offered, executed, executed.bit_count()) != (r["offered"], r["executed"], r["edits"]):
        raise ValueError("Wrong invitation or edit count")


def validate(r, task, controller, policy, model):
    if (tuple(r) != COLUMNS or (r["group"], r["model"], r["subject"], r["seed"], r["scenario"],
                               r["controller"], r["policy"]) !=
            (task.group, task.model, task.subject, task.seed, task.scenario, controller, policy)):
        raise ValueError(f"{task.key}: absent or reordered row")
    if any(not HASH.fullmatch(r[k]) for k in DIGESTS):
        raise ValueError("Malformed trajectory signature")
    validate_schedule(r, model)
    check_counts(r)
    covered = 240 if task.scenario == "gap" else DAY
    if r["observed"] != 6*covered:
        raise ValueError("Different observation count")
    for day in range(1, 7):
        outside, low, very = (r[f"d{day}_{k}"] for k in ZONE[:3])
        if not 0 <= very <= low <= outside <= covered:
            raise ValueError("Invalid daily counts")
    for k in ZONE[:3]:
        if sum(r[f"d{i}_{k}"] for i in range(1, 7)) != r[k]:
            raise ValueError("Day totals do not explain overall outcome")
    d = r["opportunity"]
    if d:
        check_counts(r, LATER)
        if (covered != DAY or r[LATER+"observed"] != covered
                or any(r[LATER+k] != r[f"d{d+1}_{k}"] for k in ZONE[:3])
                or any(r[LATER+k] > r[k] for k in (*ZONE, "rescues"))):
            raise ValueError("First day after the decision is inconsistent")
    elif any(r[LATER+k] is not None for k in COUNTS) or r["numerical_sha256"] != r["before_sha256"]:
        raise ValueError("Follow-up without a decision")


def archive(group, model=None, folder=FOLDER):
    selected = group in PLANS or group == "test"
    if selected != (model is not None):
        raise ValueError("Wrong model for experiment stage")
    info = folder/(group+".json")
    proof = json.loads(info.read_bytes())
    spec = identity(group, proof["binary_sha256"], selected)
    name = group+".csv"
    index = group+"-links.csv"
    results = {k: signature(folder/k) for k in (name, index)}
    if info.read_bytes() != encode(dict(**spec, outputs=results)):
        raise ValueError(f"{group}: different measured data or source files")
    source = iter(read(folder/name, COLUMNS))
    links = iter(read(folder/index, INDEX))
    pairs = []
    for task, link in zip(tasks(group), links, strict=True):
        if ((link["subject"], link["seed"], link["scenario"], link["runs"]) !=
                (str(task.subject), str(task.seed), task.scenario, str(len(task.controllers)*len(task.policies)))
                or any(not HASH.fullmatch(link[k]) for k in INDEX[-3:])):
            raise ValueError(f"{task.key}: broken provenance")
        inputs = set()
        for arm in task.controllers:
            arms = {}
            for policy in task.policies:
                row = next(source, None)
                if row is None:
                    raise ValueError(f"{task.key}: missing measurement")
                r = parse_row(row)
                validate(r, task, arm, policy, model)
                arms[policy] = r
                inputs.add(r["stimuli"])
            pairs.append(make(task, arm, arms))
        if len(inputs) != 1:
            raise ValueError("One external input per group was required")
    if next(source, None) is not None or len(pairs) != spec["pairs"]:
        raise ValueError("Inconsistent measurement count")
    return pairs, spec["binary_sha256"]


if __name__ == "__main__":
    import argparse
    from deferral import STAGES
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="+", choices=STAGES)
    args = parser.parse_args()
    for group in args.groups:
        choice = None
        if group == "test" or group in PLANS:
            from deferral_fit import locked
            choice = locked()
        pairs, binary = archive(group, choice)
        print(group, len(pairs), "pairs checked", binary)
