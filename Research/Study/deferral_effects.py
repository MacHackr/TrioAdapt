"""TA-14 descriptive contrasts. Count what happened after an omission, including displaced and opposite changes."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction

from deferral import LATER, percentages
from deferral_regression import mean as rational_mean
from inference import exact
from metrics import Case

CONTRASTS = dict(reach=("daily", "bound"), decision=("bound", "learned"),
                 first=("bound", "first"), total=("daily", "learned"), system=("trio", "learned"))
GLUCOSE = ("tir", "tbr70", "tbr54", "plasma_tir", "plasma_tbr70", "plasma_tbr54")
METRICS = (*GLUCOSE, "rescues", "edits", "offers")
NEXT = (*GLUCOSE, "rescues")
CLEAN = frozenset(("tir", "plasma_tir"))
FLAGS = ("eligible", "impending", "deferred", "idle", "withheld", "laterNew", "laterMissing",
         "laterUp", "favorable", "neutral", "adverse", "missedFavorable", "avoidedAdverse")


def number(x):
    if x is None:
        return None
    return x if type(x) is int else format(float(x), ".12g")


def profile(row, prefix=""):
    values = percentages(row, prefix)
    result = {k: 100-v if k in CLEAN else v for k, v in zip(GLUCOSE, values, strict=True)}
    result["rescues"] = row[prefix+"rescues"]
    if not prefix:
        result.update(edits=row["edits"], offers=row["offered"].bit_count())
    return result


def reference(pair, originals):
    case = Case("trio", pair.task.subject, pair.task.seed, pair.task.scenario, "standard")
    source = originals[case]
    if source["stimuli"] != pair.daily["stimuli"]:
        raise ValueError(f"{case.key}: unpaired original")
    offered = sum(v for k, v in source.items() if k.startswith("reviews_"))
    if offered != 5:
        raise ValueError(f"{case.key}: not five daily reviews")
    return dict(**{k: exact(source, k) for k in METRICS[:-1]}, offers=5), source["sha256"]


def changed(a, b):
    """Same time and direction are required. A reversal adds one and removes one event."""
    if len(a) != len(b):
        raise ValueError("Different observation times")
    extra = missing = 0
    for previous, following in zip(a, b, strict=True):
        if previous != following:
            extra += int(following in "+d")
            missing += int(previous in "+d")
    return extra, missing


def events(pair, after):
    """Indicators refer to the scheduling intervention within THIS controller, never to the Trio arm."""
    day = pair.opportunity
    skipped = bool(after["deferred"])
    due = pair.impending
    withheld = due and skipped
    extra, lost = changed(pair.daily["actual"][day:], after["actual"][day:])
    if extra-lost-int(withheld) != after["edits"]-pair.daily["edits"]:
        raise ValueError("Inconsistent decomposition of later changes")
    if not withheld and (extra or lost):
        raise ValueError("Later changes differ without a real omission")
    return dict(eligible=int(bool(day)), impending=int(due), deferred=int(skipped),
                idle=int(skipped and not due), withheld=int(withheld), laterNew=extra, laterMissing=lost,
                laterUp=int(withheld and "+" in after["actual"][day:]), favorable=int(skipped and pair.y == 100),
                neutral=int(skipped and pair.y == 0), adverse=int(skipped and pair.y == -100),
                missedFavorable=int(not skipped and pair.y == 100), avoidedAdverse=int(not skipped and pair.y == -100))


def delta(after, before):
    if tuple(after) != tuple(before):
        raise ValueError("Missing or reordered outcome")
    return {k: after[k]-v for k, v in before.items()}


def harms(diff):
    return [k for k in NEXT if (diff[k] < 0 if k in CLEAN else diff[k] > 0)]


def passes(diff):
    return int(diff["edits"] < 0 and not harms(diff))


@dataclass(frozen=True)
class Effect:
    pair: object
    contrast: str
    left: dict
    right: dict
    flags: dict
    tomorrow: dict | None
    left_hash: str
    right_hash: str

    @property
    def diff(self):
        return delta(self.right, self.left)

    def record(self):
        p = self.pair
        a, b = CONTRASTS[self.contrast]
        data = dict(group=p.task.group, model=p.task.model, controller=p.controller, subject=p.task.subject,
                    seed=p.task.seed, scenario=p.task.scenario, contrast=self.contrast, before=a, after=b)
        if self.contrast != "system":
            data.update(opportunity=p.opportunity, potentialLabel=p.y, **self.flags)
        for k in METRICS:
            data["before_"+k] = number(self.left[k])
            data["after_"+k] = number(self.right[k])
            data["delta_"+k] = number(self.diff[k])
        if self.contrast != "system":
            for k in NEXT:
                data["next_delta_"+k] = number(self.tomorrow[k]) if self.tomorrow is not None else None
        return dict(**data, passes=passes(self.diff), worse="|".join(harms(self.diff)),
                    source_sha256=self.left_hash, selected_sha256=self.right_hash)


def effect(pair, contrast, original=None):
    a, b = CONTRASTS[contrast]
    after = getattr(pair, b)
    right = profile(after)
    if a == "trio":
        left, earlier = reference(pair, original)
        flags, tomorrow = {}, None
    else:
        before = getattr(pair, a)
        left = profile(before)
        earlier = before["sha256"]
        flags = events(pair, after)
        tomorrow = delta(profile(after, LATER), profile(before, LATER)) if flags["deferred"] else None
        if contrast == "reach" and (before["numerical_sha256"] != after["numerical_sha256"]
                                    or left["offers"] < right["offers"]):
            raise ValueError("Exact scheduling failed")
        if flags["deferred"]:
            loss = bool(harms(delta(right, left)) or harms(tomorrow) or right["edits"] > left["edits"])
            if loss != bool(flags["adverse"]):
                raise ValueError("A single-interval disadvantage was omitted")
    return Effect(pair, contrast, left, right, flags, tomorrow, earlier, after["sha256"])


def group_mean(rows, key, which="diff"):
    return rational_mean([getattr(e, which)[key] for e in rows])


def summarize(rows, tag):
    if (not rows or len({(r.contrast, r.pair.domain, r.pair.task.group) for r in rows}) != 1
            or len({(r.pair.task.subject, r.pair.task.seed, r.pair.task.scenario) for r in rows}) != len(rows)):
        raise ValueError("Empty group, mixed contrasts or duplicate case")
    system = rows[0].contrast == "system"
    people = defaultdict(list)
    for r in rows:
        people[r.pair.task.subject].append(r)
    if len({len(v) for v in people.values()}) != 1:
        raise ValueError("Each profile must carry equal weight within a group")
    first = rows[0]
    a, b = CONTRASTS[first.contrast]
    d = {k: group_mean(rows, k) for k in METRICS}
    data = dict(group=first.pair.task.group, model=first.pair.task.model, controller=first.pair.controller,
                contrast=first.contrast, before=a, after=b, **tag, profiles=len(people), tasks=len(rows),
                fewer=sum(r.diff["edits"] < 0 for r in rows), same=sum(r.diff["edits"] == 0 for r in rows),
                more=sum(r.diff["edits"] > 0 for r in rows), anyWorse=sum(bool(harms(r.diff)) for r in rows),
                individualPass=sum(passes(r.diff) for r in rows), meanPass=passes(d), worse="|".join(harms(d)))
    if not system:
        data.update({k: sum(r.flags[k] for r in rows) for k in FLAGS})
        if (data["idle"]+data["withheld"] != data["deferred"]
                or data["favorable"]+data["neutral"]+data["adverse"] != data["deferred"]):
            raise ValueError("Incorrect omission counts")
        data["adverseFraction"] = number(Fraction(data["adverse"], data["deferred"])) if data["deferred"] else None
    for k in METRICS:
        left, right = group_mean(rows, k, "left"), group_mean(rows, k, "right")
        if right-left != d[k]:
            raise ValueError("Inconsistent pair mean")
        observed = [group_mean(v, k) for v in people.values()]
        data["before_"+k], data["after_"+k] = number(left), number(right)
        data["delta_"+k] = number(d[k])
        data["minProfile_"+k], data["maxProfile_"+k] = number(min(observed)), number(max(observed))
        if k not in GLUCOSE:
            data["beforeTotal_"+k] = sum(r.left[k] for r in rows)
            data["afterTotal_"+k] = sum(r.right[k] for r in rows)
    if not system:
        selected = [r for r in rows if r.tomorrow is not None]
        if len(selected) != data["deferred"]:
            raise ValueError("Wrong first-day denominator")
        for k in NEXT:
            data["next_delta_"+k] = number(group_mean(selected, k, "tomorrow")) if selected else None
        data["nextAnyWorse"] = sum(bool(harms(r.tomorrow)) for r in selected)
    return data
