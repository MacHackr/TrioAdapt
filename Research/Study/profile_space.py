"""TA-19: exact finite reweighting, independent of the original paired-estimate functions."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement
from math import comb, factorial, prod

import numpy as np

ENDPOINTS = tuple(
    (direction, policy, measure)
    for direction in ("up", "down")
    for policy in ("fixed", "standard")
    for measure in (("tir", "tbr70", "tbr54") if policy == "fixed" else ("tir", "tbr70", "tbr54", "edits"))
)
RULES = tuple({ "tir": ">= 0", "edits": "< 0" }.get(q, "<= 0") for _, _, q in ENDPOINTS)
DRAWS = 10_000
SEED = 20261226


def strict_array(array, ndim):
    a = np.asarray(array)
    if a.ndim != ndim or a.dtype.kind not in ("i", "u") or a.size == 0:
        raise ValueError("An exact nonempty integer array is required")
    if a.min() < -10**9 or a.max() > 10**9:
        raise ValueError("Unexpected count magnitude")
    return a.astype(np.int64, copy=False)


@dataclass(frozen=True)
class Sample:
    weights: np.ndarray
    frequency: np.ndarray

    def __post_init__(self):
        a = strict_array(self.weights, 2)
        f = strict_array(self.frequency, 1)
        if (len(a) != len(f) or not 1 <= a.shape[1] <= 8 or a.min() < 0 or f.min() < 1
                or np.any(a.sum(axis=1) != a.shape[1])):
            raise ValueError("Incorrect profile sample")
        a.flags.writeable = False
        f.flags.writeable = False
        object.__setattr__(self, "weights", a)
        object.__setattr__(self, "frequency", f)

    @property
    def draws(self):
        return int(self.frequency.sum())

    def sums(self, profile_counts):
        x = strict_array(profile_counts, 2)
        if len(x) != self.weights.shape[1]:
            raise ValueError("One complete row per subject required")
        return self.weights @ x


def multiplicities(size):
    for sample in combinations_with_replacement(range(size), size):
        counts = tuple(sample.count(i) for i in range(size))
        yield counts, factorial(size)//prod(factorial(k) for k in counts)


def successive_draws(size):
    """Expand one ordered selection at a time and merge like histograms after every draw."""
    if type(size) is not int or not 1 <= size <= 8:
        raise ValueError("Unexpected number of profiles")
    current = Counter({(0,)*size: 1})
    for _ in range(size):
        after = Counter()
        for counts, weight in current.items():
            for i in range(size):
                more = counts[:i] + (counts[i]+1,) + counts[i+1:]
                after[more] += weight
        current = after
    return current


@lru_cache(maxsize=8)
def exhaustive(size=8):
    if type(size) is not int or not 1 <= size <= 8:
        raise ValueError("Unexpected number of profiles")
    unique = dict(multiplicities(size))
    if len(unique) != comb(2*size-1, size) or unique != successive_draws(size):
        raise ValueError("The two calculations of finite frequencies disagree")
    sample = Sample(np.array(list(unique)), np.array(list(unique.values())))
    if sample.draws != size**size or np.any(sample.frequency @ sample.weights != sample.draws):
        raise ValueError("Incomplete enumeration")
    return sample


@lru_cache(maxsize=8)
def approximate(size=8):
    if type(size) is not int or not 1 <= size <= 8:
        raise ValueError("Unexpected number of profiles")
    generator = np.random.Generator(np.random.PCG64(SEED))
    chosen = generator.integers(0, size, size=(DRAWS, size))
    counts = np.stack([(chosen == i).sum(axis=1) for i in range(size)], axis=1)
    return Sample(counts, np.ones(DRAWS, dtype=np.int64))


def bounds(numbers, frequency):
    """Linear interpolation between consecutive order statistics of the expanded list."""
    x = strict_array(numbers, 1)
    f = strict_array(frequency, 1)
    if x.shape != f.shape or f.min() <= 0:
        raise ValueError("Invalid frequencies")
    order = np.argsort(x)
    sorted_values = x[order]
    cumulative = f[order].cumsum()
    count = int(cumulative[-1])

    def item(index):
        return int(sorted_values[cumulative.searchsorted(index, side="right")])

    def at(k):
        left, residue = divmod(k*(count-1), 40)
        a = item(left)
        if not residue:
            return Fraction(a)
        return a + Fraction(residue*(item(left+1)-a), 40)

    return at(1), at(39)


def condition(rule, value):
    if rule == ">= 0":
        return value >= 0
    if rule == "<= 0":
        return value <= 0
    if rule == "< 0":
        return value < 0
    raise ValueError("Unrecognised threshold")


def verdict(rule, low, high):
    if low > high:
        raise ValueError("Inverted interval")
    first, last = condition(rule, low), condition(rule, high)
    return "meets" if first and last else "uncertain" if first or last else "contradicts"


def passes(totals):
    counts = strict_array(totals, 2)
    if counts.shape[1] != len(ENDPOINTS):
        raise ValueError("All fourteen conditions are required at once")
    return np.stack([condition(rule, col) for rule, col in zip(RULES, counts.T, strict=True)], axis=1)


def distribution(totals, frequency):
    flags = passes(totals)
    f = strict_array(frequency, 1)
    if flags.shape[0] != f.size or f.min() < 1:
        raise ValueError("Mismatched or nonpositive sampling frequencies")

    def count(indices):
        return int(f[flags[:, indices].all(axis=1)].sum())

    counts = flags.sum(axis=1)
    histogram = tuple(int(f[counts == i].sum()) for i in range(len(ENDPOINTS)+1))
    glucose = [i for i, t in enumerate(ENDPOINTS) if t[-1] != "edits"]
    core = dict(all14=count(slice(None)), up7=count(slice(0, 7)), down7=count(slice(7, 14)),
                glucose12=count(glucose), edits2=count([6, 13]))
    if (sum(histogram) != int(f.sum()) or histogram[14] != core["all14"]
            or core["all14"] != min(core.values())):
        raise ValueError("Impossible joint distribution")
    return dict(draws=int(f.sum()), **core, **{f"met{i}": value for i, value in enumerate(histogram)})
