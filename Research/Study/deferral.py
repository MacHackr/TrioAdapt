"""TA-14. Registered synthetic worlds, independent prefix rule and integer pair outcomes."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from metrics import DAY, LENGTH, START
from review_bound import UP, possibilities
from schedule_cases import PLANS, fixed

SUBJECTS = (1, 2, 901, 902, 903, 904)
SCENARIOS = ("up", "down", "pulseUp", "pulseDown", "stable", "reverse", "rampUp", "rampDown",
             "strongUp", "strongDown", "mildUp", "briefUp", "bias", "compression", "unannounced", "gap")
RANGES = dict(pilot=range(10992, 11000), fit=range(11000, 11128),
              select=range(11128, 11192), test=range(11192, 11288))
CONTROLLERS = ("adapt", "combined", "memory")
POLICIES = ("daily", "first", "bound", "learned")
MODELS = ("simg", "hovorka")
ZONE = ("outside", "low", "veryLow", "plasma_outside", "plasma_low", "plasma_veryLow")
COUNTS = ("observed", *ZONE, "rescues")
FEATURES = tuple("x"+str(i) for i in range(1, 16))
CODES = dict(none="-", up="+", down="d", blocked="b", limit="l", inadequate="i", stable="s")
TOTAL = LENGTH - START
LATER = "next_"
STAGES = (*RANGES, *PLANS)


@dataclass(frozen=True)
class Task:
    group: str
    subject: int
    seed: int
    scenario: str

    @property
    def stage(self):
        return "repeat" if self.group in PLANS else self.group

    @property
    def model(self):
        return MODELS[int(self.subject > 10)]

    @property
    def controllers(self):
        return CONTROLLERS[1:] if self.group == "coordination" else CONTROLLERS

    @property
    def policies(self):
        return POLICIES if self.stage in ("test", "repeat") else POLICIES[:2]

    @property
    def key(self):
        return f"{self.group}-{self.subject}-{self.seed}-{self.scenario}"

    def arguments(self):
        tail = [self.scenario] if self.stage == "repeat" else []
        return ["defer", self.stage, str(self.subject), str(self.seed), *tail]

    def phase_initial(self):
        if self.stage == "repeat":
            return None, None
        i = SUBJECTS.index(self.subject)
        j = self.seed - (10992 if self.stage == "pilot" else 11000)
        if self.seed not in RANGES[self.group] or self.scenario != SCENARIOS[j % 16]:
            raise ValueError(f"{self.key}: outside registered design")
        return (43*i + 103*j) % DAY, (0.85, 0.93, 1, 1.08, 1.15)[(i+j) % 5]


def tasks(group):
    if group in PLANS:
        return [Task(group, c.subject, c.seed, c.scenario) for c in fixed(group, ("combined",))]
    if group not in RANGES:
        raise ValueError("Unregistered part of TA-14")
    origin = 10992 if group == "pilot" else 11000
    return [Task(group, s, k, SCENARIOS[(k-origin) % 16]) for k, s in product(RANGES[group], SUBJECTS)]


def features(seq):
    if len(seq) != DAY - 2 or any(type(x) is not int or not 39 <= x <= 400 for x in seq):
        raise ValueError("Expected 286 integer measurements")
    last = seq[-72:]
    preceding = seq[-144:-72]
    streak = 0
    for v in reversed(seq):
        if v <= 180:
            break
        streak += 1
    raw = [100, sum(v > 180 for v in seq)-72, sum(v > 250 for v in seq), sum(v < 95 for v in seq),
           sum(seq)//len(seq)-140, seq[-1]-140, sum(last)//72-140,
           sum(seq[-24:])//24-140, sum(seq[-6:])//6-140, sum(last)//72-sum(preceding)//72,
           sum(v > 180 for v in last), sum(v < 110 for v in last), min(last)-110, max(last)-180, streak]
    return [min(100, max(-100, v)) for v in raw]


@dataclass(frozen=True)
class Model:
    weights: tuple[int, ...]
    threshold: int

    def __post_init__(self):
        if (len(self.weights) != len(FEATURES) or any(type(v) is not int or abs(v) > 10**9 for v in self.weights)
                or type(self.threshold) is not int or abs(self.threshold) > 2*10**12):
            raise ValueError("Invalid fixed-point scale")

    def score(self, xs):
        if (len(xs) != len(FEATURES) or xs[0] != 100
                or any(type(v) is not int or abs(v) > 100 for v in xs)):
            raise ValueError("Invalid score input")
        return sum(x*w for x, w in zip(xs, self.weights, strict=True))


def decide(policy, day, prefix, locked, considered, model=None):
    if (policy not in POLICIES or type(day) is not int or not 1 <= day <= 5 or type(considered) is not bool
            or ((policy == "learned") != isinstance(model, Model))):
        raise ValueError("Invalid scheduling input")
    bits = possibilities(prefix, 10, locked)
    result = dict(number=day, locked=locked, directions=bits)
    eligible = not considered and day < 5 and bits == UP and all((v or 0) >= 70 for v in prefix)
    defer = False
    if eligible:
        result["features"] = features(prefix)
        if policy == "learned":
            result["score"] = model.score(result["features"])
            defer = result["score"] >= model.threshold
        else:
            defer = policy == "first"
    return dict(**result, deferred=defer, scheduled=policy == "daily" or (bool(bits) and not defer))


def counts(rows):
    if len(rows) not in (TOTAL, DAY):
        raise ValueError("Invalid measurement interval")
    def measure(values):
        return (sum(v < 70 or v > 180 for v in values), sum(v < 70 for v in values), sum(v < 54 for v in values))
    observed = [r["cgm"] for r in rows if r["cgm"] is not None]
    terms = [len(observed), *measure(observed), *measure([r["plasma"] for r in rows]),
             sum(r["rescue"] > 0 for r in rows)]
    return dict(zip(COUNTS, terms, strict=True))


def check_counts(summary, prefix=""):
    duration = DAY if prefix else TOTAL
    n = summary[prefix+"observed"]
    if (any(type(summary[prefix+k]) is not int for k in COUNTS) or not 0 < n <= duration
            or not 0 <= summary[prefix+"rescues"] <= duration):
        raise ValueError("Invalid coverage or rescue count")
    for start, bound in ((0, n), (3, duration)):
        a, b, c = (summary[prefix+k] for k in ZONE[start:start+3])
        if not 0 <= c <= b <= a <= bound:
            raise ValueError("Contradictory time in glucose zones")


def label(before, skipped):
    """Both branches must have the same number of observed samples; losses are whole ticks."""
    if before["opportunity"] != skipped["opportunity"]:
        raise ValueError("Counterfactual does not start from the same opportunity")
    worse = skipped["edits"] > before["edits"]
    for prefix in ("", LATER) if before["opportunity"] else ("",):
        check_counts(before, prefix)
        check_counts(skipped, prefix)
        if before[prefix+"observed"] != skipped[prefix+"observed"]:
            raise ValueError("Measurement counts changed with scheduling")
        worse |= any(skipped[prefix+k] > before[prefix+k] for k in (*ZONE, "rescues"))
    if not before["opportunity"]:
        if before["edits"] != skipped["edits"] or any(before[k] != skipped[k] for k in COUNTS):
            raise ValueError("Outcomes changed without a decision")
        return None
    return -100 if worse else 100 * int(skipped["edits"] < before["edits"])


def percentages(row, prefix=""):
    check_counts(row, prefix)
    duration = DAY if prefix else TOTAL
    return tuple(Fraction(row[prefix+k]*100, row[prefix+"observed"] if i < 3 else duration)
                 for i, k in enumerate(ZONE))
