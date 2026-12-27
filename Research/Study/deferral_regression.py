"""TA-14 finite, integer score. Exact ridge fit and the prespecified six-domain threshold comparison."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import product

from deferral import CONTROLLERS, FEATURES, MODELS, ZONE, Model, percentages

PENALTY = 40000
QUANTA = 1000000
POSITIONS = (10, 20, 35, 50, 75, 100)
DOMAINS = tuple(product(MODELS, CONTROLLERS))
COST = (1, 3, 10, 1, 3, 10)


def solve(matrix, target):
    """Gauss-Jordan on fractions, followed by exact substitution in the untouched equations."""
    n = len(matrix)
    if n == 0 or len(target) != n or any(len(row) != n for row in matrix):
        raise ValueError("Non-square normal equations")
    augmented = [[*(Fraction(v) for v in x), Fraction(y)] for x, y in zip(matrix, target, strict=True)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if augmented[i][j]), None)
        if pivot is None:
            raise ValueError("Singular normal equations")
        augmented[j], augmented[pivot] = augmented[pivot], augmented[j]
        scale = augmented[j][j]
        augmented[j] = [v / scale for v in augmented[j]]
        for i in range(n):
            if i != j and (factor := augmented[i][j]):
                augmented[i] = [a - factor*b for a, b in zip(augmented[i], augmented[j], strict=True)]
    weights = tuple(row[-1] for row in augmented)
    if any(sum(a*b for a, b in zip(row, weights, strict=True)) != value
           for row, value in zip(matrix, target, strict=True)):
        raise ArithmeticError("Nonzero residual in exact normal equations")
    return weights


@dataclass(frozen=True)
class Fit:
    normal: tuple[tuple[int, ...], ...]
    rhs: tuple[int, ...]
    weights: tuple[Fraction, ...]
    fixed: tuple[int, ...]
    scores: tuple[int, ...]


def fit(records):
    """(x, y) records are supplied only for eligible histories in the registered training set."""
    d = len(FEATURES)
    if not records:
        raise ValueError("No fit possible without an opportunity")
    normal = [[int(i == j and j != 0)*PENALTY for i in range(d)] for j in range(d)]
    rhs = [0]*d
    verify = Model((0,)*d, 0)
    for xs, y in records:
        verify.score(xs)
        if type(y) is not int or y not in (-100, 0, 100):
            raise ValueError("Wrong technical loss")
        for i, xi in enumerate(xs):
            rhs[i] += xi*y
            for j, xj in enumerate(xs):
                normal[i][j] += xi*xj
    weights = solve(normal, rhs)
    fixed = tuple(round(v*QUANTA) for v in weights)
    model = Model(fixed, 0)
    scores = tuple(model.score(xs) for xs, _ in records)
    return Fit(tuple(map(tuple, normal)), tuple(rhs), weights, fixed, scores)


def thresholds(scores):
    ordered = sorted(scores, reverse=True)
    if not ordered or any(type(v) is not int for v in ordered):
        raise ValueError("Integer training scores required")
    return tuple(ordered[(len(ordered)*p+99)//100-1] for p in POSITIONS)


def mean(xs):
    if not xs:
        raise ValueError("No samples")
    return Fraction(sum(xs), len(xs))


def positive(values):
    return max(Fraction(), *values)


@dataclass(frozen=True)
class Difference:
    domain: tuple[str, str]
    eligible: bool
    impending: bool
    score: int | None
    y: int | None
    delta: tuple[Fraction, ...]
    rescues: int
    edits: int

    def applies(self, p, threshold):
        if not self.eligible or p == "never":
            return False
        if p == "always":
            return True
        if self.score is None or type(threshold) is not int:
            raise ValueError("Missing selected boundary")
        return self.score >= threshold


def difference(pair, model):
    x = pair.inputs
    if (x is None) != (pair.y is None):
        raise ValueError("Missing eligible label")
    a, b = pair.daily, pair.first
    delta = tuple(z-y for y, z in zip(percentages(a), percentages(b), strict=True))
    return Difference(pair.domain, x is not None, pair.impending, model.score(x) if x else None, pair.y,
                      delta, b["rescues"]-a["rescues"], b["edits"]-a["edits"])


@dataclass(frozen=True)
class Group:
    model: str
    controller: str
    tasks: int
    eligible: int
    impending: int
    deferred: int
    withheld: int
    favorable: int
    neutral: int
    adverse: int
    zones: tuple[Fraction, ...]
    penalty: Fraction
    rescues: Fraction
    edits: Fraction

    @property
    def loss_rate(self):
        return Fraction(self.adverse, self.tasks)


def cell(data, domain, p, boundary):
    selected = [x for x in data if x.domain == domain]
    n = len(selected)
    if not n:
        raise ValueError(f"{domain}: missing model and controller")
    used = [x for x in selected if x.applies(p, boundary)]
    def total(values):
        return Fraction(sum(values), n)
    zones = tuple(total(x.delta[i] for x in used) for i in range(len(ZONE)))
    penalty = positive([a*b for a, b in zip(zones, COST, strict=True)])
    return Group(*domain, n, sum(x.eligible for x in selected), sum(x.impending for x in selected),
                 len(used), sum(x.impending for x in used), sum(x.y == 100 for x in used),
                 sum(x.y == 0 for x in used), sum(x.y == -100 for x in used), zones, penalty,
                 total(x.rescues for x in used), total(x.edits for x in used))


@dataclass(frozen=True)
class Candidate:
    p: int | str
    threshold: int | None
    groups: tuple[Group, ...]

    @property
    def support(self):
        return tuple(sum(g.withheld for g in self.groups if g.model == model) for model in MODELS)

    @property
    def sufficient(self):
        return min(self.support) >= 4

    @property
    def objective(self):
        return (max(g.penalty for g in self.groups), positive([g.rescues for g in self.groups]),
                positive([g.edits for g in self.groups]), mean([g.edits for g in self.groups]),
                mean([g.loss_rate for g in self.groups]))

    @property
    def rank(self):
        if self.p not in POSITIONS:
            raise ValueError("Control is excluded from selection")
        return (*self.objective, POSITIONS.index(self.p))


def compare(data, boundaries):
    if len(boundaries) != len(POSITIONS) or set(x.domain for x in data) != set(DOMAINS):
        raise ValueError("Incomplete threshold set or calibration matrix")
    options = [*zip(POSITIONS, boundaries, strict=True), ("never", None), ("always", None)]
    return tuple(Candidate(p, threshold, tuple(cell(data, d, p, threshold) for d in DOMAINS))
                 for p, threshold in options)


def choose(candidates):
    if tuple(x.p for x in candidates) != (*POSITIONS, "never", "always"):
        raise ValueError("Unexpected order, duplicate or omitted candidates")
    supported = [x for x in candidates if x.p in POSITIONS and x.sufficient]
    if not supported:
        return next(x for x in candidates if x.p == 100)
    return min(supported, key=lambda x: x.rank)
