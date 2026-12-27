"""TA-10a. Joint inference of an unknown stationary mismatch and two competing change durations."""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product

import numpy as np

from regime_table import GRID, labels, QUANTA
from regime_audit import STEPS

BIASES = .09 * np.arange(-2, 3, dtype=np.float64)
SHIFTS = GRID[2:-2].copy()
ACTIVE = np.array([0, 1, 2, 4, 5, 6])
INDICES = np.array([3, *ACTIVE, *ACTIVE])
STATE_SHIFT = SHIFTS[INDICES]
MASS = np.array([1., 2., 1., 1., 2., 1.])/8
SWITCH = 1/120
CELLS = len(BIASES)*len(INDICES)


@dataclass(frozen=True)
class Parameters:
    index: int
    power: float
    onset: int
    brief: int
    sustained: int
    diffuse: bool

    def initial(self, method="joint"):
        if method not in ("joint", "long", "zero"):
            raise ValueError("Invalid temporal method")
        bias = np.ones(5)/5 if self.diffuse else np.array([1., 4., 6., 4., 1.])/16
        if method == "zero":
            bias = np.array([0., 0., 1., 0., 0.])
        fresh = np.zeros(13)
        short = 0. if method == "long" else .5
        fresh[1:7] = short*MASS
        fresh[7:] = (1-short)*MASS
        state = .04*fresh
        state[0] = .96
        return bias[:, None]*state[None, :], fresh


def design():
    options = product((.12, .25, .45, .8, 1.), (48, 120, 240), (6, 15), (80, 192), (False, True))
    return [Parameters(idx, *args) for idx, args in enumerate(options)]


def coarse(labels11):
    clipped = labels11[..., 2:-2].copy()
    clipped[..., 0] += labels11[..., :2].sum(axis=-1)
    clipped[..., -1] += labels11[..., -2:].sum(axis=-1)
    return clipped


def discretize(values):
    return coarse(labels(values.ravel())).reshape((*values.shape, 7))


def marginal(state):
    result = np.empty((*state.shape[:-2], 7))
    weights = state.sum(axis=-2)
    result[..., 3] = weights[..., 0]
    result[..., ACTIVE] = weights[..., 1:7] + weights[..., 7:]
    return result


def error_rps(estimated, target):
    return np.mean(np.square(np.cumsum(estimated-target, axis=-1)[..., :-1]), axis=-1)


def parameters_by_case(data, model):
    """Integer observations only. One row of zeros for an unusable block, masked by the support."""
    shape = (len(data.sources), len(STEPS))
    count = data.blocks["count"].to_numpy().reshape(shape)
    logits = np.zeros((len(data.blocks), 11), dtype=np.int64)
    logits[data.eligible] = model.evaluate(data.terms)
    return count, logits.reshape((*shape, 11))


def likelihood(count, logits, log_prior, edits=None):
    """Return log evidence before power weighting. e describes known changes since initialization."""
    if logits.shape != (*count.shape, 11) or log_prior.shape != (11,):
        raise ValueError("Inconsistent observation matrix")
    if np.any((count < 0) | (count > 12)) or not np.isfinite(logits).all():
        raise ValueError("Invalid evidence bounds")
    if edits is None:
        edits = np.zeros(count.shape)
    if edits.shape != count.shape or not np.isfinite(edits).all():
        raise ValueError("Inconsistent edit history")
    ratios = (logits - log_prior)/QUANTA
    centered = np.maximum(-6., ratios - np.max(ratios, axis=-1, keepdims=True))
    coordinates = BIASES[:, None]+SHIFTS[None, :]
    loc = np.clip((coordinates-edits[..., None, None])/.12+5, 0, 10)
    lo = loc.astype(np.int64)
    frac = loc - lo
    cells = centered[..., None, :]
    a = np.take_along_axis(cells, lo, -1)
    b = np.take_along_axis(cells, np.minimum(lo+1, 10), -1)
    support = np.where(count >= 8, count/12., 0.)
    log_evidence = ((1-frac)*a+frac*b)*support[..., None, None]
    return np.ascontiguousarray(log_evidence[..., INDICES].swapaxes(0, 1))


def transition(state, p, fresh):
    nxt = np.empty_like(state)
    short = state[:, :, 1:7].sum(axis=-1)
    long = state[:, :, 7:].sum(axis=-1)
    departing = state[:, :, 0] / p.onset
    active = departing + (short + long)*SWITCH
    nxt[:, :, 0] = state[:, :, 0] - departing + short/p.brief + long/p.sustained
    nxt[:, :, 1:7] = state[:, :, 1:7] * (1-SWITCH-1/p.brief)
    nxt[:, :, 7:] = state[:, :, 7:] * (1-SWITCH-1/p.sustained)
    nxt += active[:, :, None]*fresh
    return nxt


def filter_sequence(p, count, evidence, method="joint"):
    """Time-major evidence, outputs in history-major order. No future measurements enter an update."""
    n, hours = count.shape
    if evidence.shape != (hours, n, 5, 13):
        raise ValueError("Invalid evidence shape")
    start, fresh = p.initial(method)
    state = np.broadcast_to(start, (n, 5, 13)).copy()
    unsupported = np.zeros(n, dtype=np.int64)
    restart = np.zeros(n, dtype=bool)
    result = np.empty_like(evidence)
    for t in range(hours):
        if t:
            state = transition(state, p, fresh)
            state[restart] = start
        state *= evidence[t]
        state /= state.sum(axis=(1, 2), keepdims=True)
        unsupported = np.where(count[:, t] >= 8, 0, unsupported+1)
        restart = unsupported >= 6
        state[restart] = start
        result[t] = state
    if not np.all(np.isfinite(result)) or np.any(result < 0):
        raise ValueError("Degenerate temporal distribution")
    return result.swapaxes(0, 1)


def run(p, count, log_evidence, method="joint"):
    return filter_sequence(p, count, np.exp(p.power*log_evidence), method)


def summarize(state):
    probability = marginal(state)
    change = probability @ SHIFTS
    bias = state.sum(axis=-1) @ BIASES
    effective = change + bias
    variance = (state * (BIASES[:, None]+STATE_SHIFT[None, :])**2).sum(axis=(-2, -1)) - effective**2
    return dict(probability=probability, change=change, bias=bias, effective=effective,
                sd=np.sqrt(np.maximum(0., variance)), brief=state[..., 1:7].sum(axis=(-2, -1)),
                sustained=state[..., 7:].sum(axis=(-2, -1)))
