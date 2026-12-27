"""Independent TA-09 feature extraction and review labels. All inputs are synthetic CGM histories."""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json

DAY = 288
EARLY = 216
HORIZON = 72
WIDTH = 44
SUBJECTS = (1, 2, 901, 902, 903, 904)
SCENARIOS = ("up", "down", "stable", "pulseUp", "pulseDown", "briefUp", "briefDown", "reverse",
             "rampUp", "rampDown", "bias", "compression", "gap", "unannounced")
CONTROLLERS = ("combined", "memory")
TRAIN = tuple(range(9070, 9088))
CALIBRATION = tuple(range(9088, 9100))
PILOTS = ((1, 9067, "gap"), (2, 9068, "reverse"), (901, 9069, "down"), (904, 9067, "unannounced"))
DIRECTIONS = ("up", "down")
FAMILIES = ("sim", "hov")
NAMES = tuple(f"h{hours}_{name}" for hours in (1, 3, 6, 18)
              for name in ("n", "under54", "under70", "under85", "over160", "over180", "over250",
                           "total", "min", "max", "last"))


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return sha256(raw).hexdigest()


def design():
    return list(product(SUBJECTS, TRAIN + CALIBRATION, SCENARIOS))


def valid(tape, length):
    if (len(tape) != length or
            any(x is not None and (type(x) is not int or not 39 <= x <= 400) for x in tape)):
        raise ValueError(f"Expected {length} synthetic measurements, including gaps")
    return [x for x in tape if x is not None]


def insufficient(values, length):
    return len(valid(values, length)) * 10 < 9 * length


def features(early):
    valid(early, EARLY)
    fields = []
    for span in (12, 36, 72, EARLY):
        observed = [x for x in early[-span:] if x is not None]
        if observed:
            fields.extend((len(observed), *(sum(x < limit for x in observed) for limit in (54, 70, 85)),
                           *(sum(x > limit for x in observed) for limit in (160, 180, 250)),
                           sum(observed), min(observed), max(observed), observed[-1]))
        else:
            fields.extend([0] * 11)
    if len(fields) != WIDTH:
        raise ValueError("Malformed model inputs")
    return tuple(fields)


def review(values, locked, tenths):
    """Daily TA-01 observer with integer cutoffs. The calling loop decides whether it may update."""
    data = valid(values, DAY)
    n = len(data)
    if n < 260:
        return "inadequate"
    count_low = sum(x < 70 for x in data)
    if 25 * count_low > n or 100 * sum(x < 54 for x in data) > n:
        direction = "down"
    elif 4 * sum(x > 180 for x in data) > n and 100 * count_low < n:
        direction = "up"
    else:
        return "stable"
    if locked:
        return "blocked"
    if (tenths == 7 and direction == "down") or (tenths == 13 and direction == "up"):
        return "limit"
    return direction


def change(event):
    return int(event == "up") - int(event == "down")


@dataclass(frozen=True)
class Example:
    subject: int
    seed: int
    scenario: str
    controller: str
    day: int
    locked: bool
    insufficient: bool
    event: str
    vector: tuple[int, ...]

    @property
    def open(self):
        return not self.locked and not self.insufficient

    @property
    def family(self):
        return "sim" if self.subject < 900 else "hov"

    @property
    def group(self):
        return self.subject, self.seed, self.scenario


def verify(record, key):
    subject, seed, scenario = key
    if (set(record) != {"subject", "seed", "scenario", *CONTROLLERS} or
            any(type(x) is not int for x in (record["subject"], record["seed"])) or
            (record["subject"], record["seed"], record["scenario"]) != key or subject not in SUBJECTS or
            scenario not in SCENARIOS or not 9067 <= seed <= 9099):
        raise ValueError(f"Unexpected synthetic development case {key}")
    samples = []
    for controller in CONTROLLERS:
        locked, tenths = False, 10
        days = record[controller]
        if not isinstance(days, list) or len(days) != 5:
            raise ValueError("Five review days required")
        for day, item in enumerate(days, start=1):
            if set(item) != {"readings", "locked", "event", "features", "insufficient"}:
                raise ValueError("Unexpected inputs or omitted check")
            series = item["readings"]
            observed = valid(series, DAY)
            event = review(series, locked, tenths)
            early = series[:EARLY]
            vector = features(early)
            missing = insufficient(early, EARLY)
            if ((scenario != "gap" and len(observed) != DAY) or (scenario == "gap" and len(observed) != 240)
                    or item["locked"] is not locked or item["insufficient"] is not missing or item["event"] != event
                    or tuple(item["features"]) != vector or any(type(x) is not int for x in item["features"])):
                raise ValueError(f"{key} / {controller} / {day}: evidence mismatch")
            samples.append(Example(subject, seed, scenario, controller, day, locked, missing, event, vector))
            locked = event in DIRECTIONS
            tenths += change(event)
    return samples
