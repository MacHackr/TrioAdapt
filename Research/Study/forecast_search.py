"""Independent TA-04 development measurements and predeclared ranking. No evaluation profiles."""
from fractions import Fraction
from itertools import product
from statistics import fmean
from functools import lru_cache
import math
import re

from metrics import DAY, HOUR, WINDOW, SCENARIOS
from campaign import design

SHORT = SCENARIOS + ("reverse", "unannounced")
SUBJECTS, _, SCENES, _, _ = design("development")
ARMS = ("fixed", "standard")
FAMILIES = (("sim", frozenset((1, 2))), ("hov", frozenset((901, 902, 903, 904))))
KEYS = ("subject", "seed", "scenario", "policy")
COUNTS = ("observed", "outside", "low", "veryLow", "modelLow", "modelVeryLow",
          "dayTwo", "dayTwoOutside", "rescues", "edits", "prevented", "reactionSteps", "returnSteps", "falseShift")
FIELDS = KEYS + ("tape",) + COUNTS
N = 6 * DAY
WEIGHTS = {"low": 6, "veryLow": 24, "modelLow": 4, "modelVeryLow": 16}
GROUPS = {
    "change": {
        "pressure": (2, .10, .42, .27), "span": (3, 3, 11, 6), "anchorWeight": (5, .2, .95, .7),
        "forward": (7, .04, .75, .45), "reversal": (11, .35, 2.10, 1.15), "ambiguity": (13, .3, 1, .85),
        "deadband": (17, 0, .05, .018), "riseWeight": (19, .60, 1.15, .90), "fallWeight": (23, .72, 1.25, 1)
    },
    "prediction": {
        "gain": (29, .08, .95, .55), "tailWeight": (31, .02, 1, .45), "halfLife": (37, 12, 90, 36),
        "ridge": (41, 1.5, 18, 6), "clip": (43, 20, 70, 45)
    }
}


def parameters(index):
    """Regenerate the declared candidate independently of the Swift encoder."""
    if index == -1:
        return None
    if not 0 <= index <= 512:
        raise ValueError(f"Unknown candidate {index}")
    result = {}
    for group, keys in GROUPS.items():
        result[group] = {}
        for key, (base, low, high, original) in keys.items():
            n, place, u = index, 1., 0.
            while n:
                n, digit = divmod(n, base)
                place /= base
                u += place * digit
            value = low + u * (high - low) if index else original
            result[group][key] = int(value) if key == "span" else float(value)
    return result


@lru_cache(maxsize=2)
def expected(stage):
    if stage == 1:
        return frozenset(product(SUBJECTS, (9011,), SHORT, ("fixed",)))
    if stage == 2:
        return frozenset(product(SUBJECTS, (9021, 9022, 9023), SCENES, ARMS))
    raise ValueError(f"Unknown stage {stage}")


def key(row):
    return tuple(row[k] for k in KEYS)


def validate_counts(row):
    scene, policy = row["scenario"], row["policy"]
    if type(row["subject"]) is not int or type(row["seed"]) is not int or policy not in ARMS or scene not in SCENES:
        raise ValueError("Malformed development key")
    if set(row) != set(FIELDS) or any(type(row[k]) is not int or row[k] < 0 for k in COUNTS):
        raise ValueError("Malformed integer counts")
    if not isinstance(row["tape"], str) or not re.fullmatch(r"[a-f0-9]{1,16}", row["tape"]):
        raise ValueError("Invalid stimulus checksum")
    per_day = DAY - 4 * HOUR if scene == "gap" else DAY
    if row["observed"] != per_day * 6 or row["dayTwo"] != per_day:
        raise ValueError("Unplanned sensor coverage")
    if not (row["veryLow"] <= row["low"] <= row["outside"] <= row["observed"]
            and row["modelVeryLow"] <= row["modelLow"] <= N
            and row["dayTwoOutside"] <= min(row["dayTwo"], row["outside"])
            and row["outside"] - row["dayTwoOutside"] <= row["observed"] - row["dayTwo"]
            and row["edits"] + row["prevented"] <= (0 if policy == "fixed" else 5)
            and row["edits"] <= 3 and row["rescues"] <= N // 6):
        raise ValueError("Inconsistent totals")
    pulse, brief = scene.startswith("pulse"), scene.startswith("brief")
    phase = DAY if pulse else (3 * DAY if scene == "reverse" else N)
    active = pulse or scene in ("up", "down", "rampUp", "rampDown", "reverse")
    fixed = policy == "fixed"
    if not (WINDOW <= row["reactionSteps"] <= phase if fixed and active else row["reactionSteps"] == 0):
        raise ValueError("Reaction window disagrees with protocol")
    remaining = N - (DAY if pulse else WINDOW)
    if not (WINDOW <= row["returnSteps"] <= remaining if fixed and (pulse or brief) else row["returnSteps"] == 0):
        raise ValueError("Return window disagrees with protocol")
    if row["falseShift"] > int(fixed and not (active or brief)):
        raise ValueError("False shift in an ineligible case")


def verify(result, stage, index, reference=None):
    if type(result["index"]) is not int or type(result["stage"]) is not int:
        raise ValueError("Malformed index or stage")
    if result["index"] != index or result["stage"] != stage or result.get("parameters") != parameters(index):
        raise ValueError("Candidate, stage or parameters do not match locked input")
    cases = {}
    for row in result["rows"]:
        validate_counts(row)
        case = key(row)
        if case in cases:
            raise ValueError("Repeated development case")
        if reference is not None and (case not in reference or reference[case]["tape"] != row["tape"]):
            raise ValueError(f"Unpaired exposure at {case}")
        cases[case] = row
    if cases.keys() != expected(stage):
        raise ValueError("Development matrix differs from the declared one")
    return cases


def loss(r):
    score = 100 * (r["outside"] + 6 * r["low"] + 24 * r["veryLow"]) / r["observed"]
    score += 100 * (4 * r["modelLow"] + 16 * r["modelVeryLow"]) / N
    score += .8 * r["rescues"] + 1.5 * r["edits"] + .35 * r["prevented"]
    score += (r["reactionSteps"] + r["returnSteps"]) / (12 * HOUR) + 3 * r["falseShift"]
    if r["scenario"].startswith("pulse"):
        score += 25 * r["dayTwoOutside"] / r["dayTwo"]
    return score


def differences(series, base, names):
    # Both observed-count denominators are integer multiples of 12. Avoid floats in the primary ordering.
    totals = {name: {} for name in names}
    for r in series:
        reference = base[key(r)]
        for name, by_size in totals.items():
            size = N if name.startswith("model") else r["observed"]
            by_size[size] = by_size.get(size, 0) + r[name] - reference[name]
    return {name: sum(Fraction(100 * diff, size * len(series)) for size, diff in by_size.items())
            for name, by_size in totals.items()}


def rank(result, base):
    index = result["index"]
    if index == -1:
        raise ValueError("The fixed reference cannot enter the ranking")
    cells = verify(result, result["stage"], index, base)
    positive = Fraction()
    scores, details = [], {}
    for prefix, subjects in FAMILIES:
        series = [cells[k] for k in sorted(cells) if k[0] in subjects]
        differences_by_metric = differences(series, base, ("outside", *WEIGHTS))
        positive += sum(weight * max(0, differences_by_metric[name]) for name, weight in WEIGHTS.items())
        losses = sorted((loss(r) for r in series), reverse=True)
        mean, tail = fmean(losses), fmean(losses[:math.ceil(len(losses)/5)])
        score = .65 * mean + .35 * tail + 3 * max(0, float(differences_by_metric["outside"]))
        scores.append(score)
        details.update({prefix + "_mean": mean, prefix + "_tail": tail, prefix + "_score": score})
        details.update({prefix + "_delta_" + name: float(value) for name, value in differences_by_metric.items()})
    if not all(map(math.isfinite, scores)):
        raise ValueError("Nonfinite loss")
    flat = {key: value for group in result["parameters"].values() for key, value in group.items()}
    return {"index": index, "n": len(cells), "priority": str(positive), "score": fmean(scores), **details,
            **{name: flat[name] for group in GROUPS.values() for name in group}}


def order(row):
    return (Fraction(row["priority"]), float(row["score"]), int(row["index"]))


def shortlist(rows):
    if len(rows) != 513 or {r["index"] for r in rows} != set(range(513)):
        raise ValueError("Incomplete first pass")
    return sorted({row["index"] for row in sorted(rows, key=order)[:24]} | {0})
