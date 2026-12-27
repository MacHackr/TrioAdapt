"""TA-12 exact per-world outcome targets. All comparisons use integer synthetic observation counts."""
from __future__ import annotations

from dataclasses import dataclass

from inference import MAIN_ZONES, count_at
from metrics import DAY, LENGTH, START

N = LENGTH - START
LENSES = {"sensor": 3, "guarded": 7, "daily": 25}
SLOTS = 5
FULL = (1 << SLOTS) - 1
MASKS = range(1 << SLOTS)
POSSIBLE = tuple(i for i in MASKS if not (i & (i << 1)))
TARGETS = ("own", "trio")


def loss_vector(row):
    """Smaller is better for every coordinate. Require a fully observed six-day task."""
    if row["coverage"] != 100 or row["plasma_coverage"] != 100:
        raise ValueError("Missing or unequal observation time")
    def zones(prefix, n):
        target, low, very = (count_at(row[prefix+k], n) for k in MAIN_ZONES)
        if not 0 <= very <= low <= n-target:
            raise ValueError("Incompatible glucose counts")
        return (n-target, low, very)
    aggregate = zones("", N)
    days = [zones(f"d{i}_", DAY) for i in range(1, 7)]
    if tuple(map(sum, zip(*days, strict=True))) != aggregate:
        raise ValueError("Daily zones do not explain the complete sensor trajectory")
    rescue = row["rescues"]
    if rescue < 0 or int(rescue) != rescue:
        raise ValueError("Invalid rescue count")
    return (*aggregate, *zones("plasma_", N), int(rescue), *(v for day in days for v in day))


def validate_vector(loss):
    if len(loss) != LENSES["daily"] or any(type(v) is not int or v < 0 for v in loss):
        raise ValueError("All 25 loss components must be nonnegative integers")
    for start in (0, 3, *range(7, 25, 3)):
        outside, low, very = loss[start:start+3]
        if not very <= low <= outside <= (N if start < 7 else DAY):
            raise ValueError("Out-of-range count")
    if tuple(sum(loss[k::3]) for k in (7, 8, 9)) != tuple(loss[:3]):
        raise ValueError("Inconsistent daily counts")


def meets(x, target, lens):
    end = LENSES[lens]
    if len(x) < end or len(target) < end:
        raise ValueError("Outcome target is incomplete")
    return all(a <= b for a, b in zip(x[:end], target[:end], strict=True))


def relation(a, b, lens):
    less = meets(a, b, lens)
    more = meets(b, a, lens)
    if less and more:
        return "equal"
    if less:
        return "fixed"
    return "daily" if more else "mixed"


@dataclass(frozen=True)
class Bound:
    status: str
    minimum: int | None
    maximum: int | None

    @property
    def resolved(self):
        return self.status in ("zero", "exact", "bounded")


def bounds(fixed, daily, cost, target, lens):
    """One lower and one witnessed upper bound. An open case is never counted as zero."""
    if type(cost) is not int or not 0 <= cost <= 3:
        raise ValueError("Invalid daily edit count")
    if cost == 0 and fixed != daily:
        raise ValueError("Different numerical outcomes without an executed change")
    if meets(fixed, target, lens):
        return Bound("zero", 0, 0)
    if meets(daily, target, lens):
        return Bound("exact" if cost == 1 else "bounded", 1, cost)
    return Bound("open", 1, None) if cost else Bound("impossible", None, None)


def classify(candidate, reference):
    """Cost comparison for one *shared* target, with no imputation for an unconstrained oracle."""
    if not reference.resolved:
        raise ValueError("The daily reference must reach its own target")
    if candidate.status == "impossible":
        return "impossible"
    if not candidate.resolved:
        return "open"
    if candidate.maximum < reference.minimum:
        return "fewer"
    if candidate.minimum > reference.maximum:
        return "more"
    if candidate.minimum == candidate.maximum == reference.minimum == reference.maximum:
        return "equal"
    return "overlap"


@dataclass(frozen=True)
class Branch:
    """One class of schedules with exactly the same executed edits."""
    offered: int
    possible: int
    executed: int
    loss: tuple[int, ...]

    def __post_init__(self):
        if any(type(m) is not int or m not in MASKS for m in (self.offered, self.possible, self.executed)):
            raise ValueError("Expected five valid invitation bits")
        if (self.executed != self.offered & self.possible or self.executed not in POSSIBLE
                or self.possible & (self.executed << 1)):
            raise ValueError("Noncausal edit mask or cooldown violation")
        validate_vector(self.loss)

    def members(self):
        return tuple(m for m in MASKS if m & self.possible == self.executed)


def partition(branches):
    members = {}
    if not 1 <= len(branches) <= len(POSSIBLE):
        raise ValueError("Impossible number of schedule classes")
    for branch in branches:
        for i in branch.members():
            if i in members:
                raise ValueError("Overlapping schedule classes")
            members[i] = branch
    if members.keys() != set(MASKS):
        raise ValueError("Schedules missing from exhaustive search")
    return members


def minimum(branches, target, lens):
    """Retrospective best-case schedule. The selected mask is not available at decision time."""
    plans = partition(branches)
    feasible = [m for m in MASKS if meets(plans[m].loss, target, lens)]
    patterns = {plans[m].executed for m in feasible}
    if not feasible:
        return Bound("impossible", None, None), None, 0, 0
    best = min(feasible, key=lambda m: (plans[m].executed.bit_count(), m.bit_count(), m))
    n = plans[best].executed.bit_count()
    if plans[best].executed != best:
        raise ValueError("A redundant invitation remained in the minimizing schedule")
    return Bound("exact" if n else "zero", n, n), best, len(feasible), len(patterns)
