"""TA-10. Empirical frequency, linear softmax, and one hidden layer. Synthetic histories only."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from regime_table import GRID, labels, QUANTA

HIDDEN = 24
EPOCHS = 36
BATCH = 2048
PENALTY = .00005


def distribution(logits):
    if logits.ndim != 2 or logits.shape[1] != len(GRID) or not np.isfinite(logits).all():
        raise ValueError("Invalid classifier output")
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    probability = np.exp(shifted)
    return probability/probability.sum(axis=1, keepdims=True)


def cross_entropy(probability, target):
    return -(target * np.log(np.maximum(probability, 1e-300))).sum(axis=1)


def metrics(probabilities, actual, weights):
    target = labels(actual)
    error = probabilities @ GRID - actual
    cumulative = (probabilities-target).cumsum(axis=1)[:, :-1]
    def average(values):
        return float(np.average(values, weights=weights))
    return dict(cross_entropy=average(cross_entropy(probabilities, target)), mae=average(np.abs(error)),
                bias=average(error), rps=average(np.mean(cumulative*cumulative, axis=1)),
                rmse=average(error**2))


@dataclass
class Transform:
    mean: np.ndarray
    scale: np.ndarray
    prior: np.ndarray

    @classmethod
    def from_samples(cls, x, target, weights):
        values = x/QUANTA
        mean = np.average(values, axis=0, weights=weights)
        sd = np.sqrt(np.average((values-mean)**2, axis=0, weights=weights))
        basic = np.maximum(1e-8, np.average(target, axis=0, weights=weights))
        return cls(mean, np.maximum(sd, .03), basic / basic.sum())

    def apply(self, x):
        return np.ascontiguousarray(np.clip((x/QUANTA - self.mean)/self.scale, -5., 5.))


def initialize(prior, size, nonlinear):
    base = np.log(prior)
    if not nonlinear:
        return [np.zeros((size, len(base))), base]
    rng = np.random.Generator(np.random.PCG64(20261227))
    def matrix(a, b):
        radius = np.sqrt(6/(a+b))
        return rng.uniform(-radius, radius, size=(a, b)).astype(np.float64)
    return [matrix(size, HIDDEN), np.zeros(HIDDEN), matrix(HIDDEN, len(base)), base]


def forward(inputs, tensors):
    if len(tensors) == 2:
        return inputs, inputs @ tensors[0] + tensors[1]
    w1, b1, w2, b2 = tensors
    hidden = np.tanh(inputs @ w1 + b1)
    return hidden, hidden @ w2 + b2


def gradient(x, y, weights, tensors):
    hidden, logits = forward(x, tensors)
    delta = (distribution(logits) - y) * (weights[:, None]/len(x))
    last = [hidden.T @ delta + PENALTY * tensors[-2], delta.sum(axis=0)]
    if len(tensors) == 2:
        return last
    first = (delta @ tensors[2].T) * (1-hidden**2)
    return [x.T @ first + PENALTY * tensors[0], first.sum(axis=0), *last]


class Adam:
    def __init__(self, tensors):
        self.first = [np.zeros_like(p) for p in tensors]
        self.second = [np.zeros_like(p) for p in tensors]
        self.step = 0

    def advance(self, tensors, gradients, rate):
        self.step += 1
        for p, g, a, b in zip(tensors, gradients, self.first, self.second, strict=True):
            a *= .9
            a += .1*g
            b *= .999
            b += .001*g*g
            p -= rate*(a/(1-.9**self.step))/(np.sqrt(b/(1-.999**self.step))+1e-8)


def train(transform, fit, stopping, nonlinear):
    """No seeds, subject labels, signal conditions or truth enter the predictor matrix."""
    inputs = transform.apply(fit.terms)
    targets = labels(fit.outcome)
    weights = fit.weights
    validation = transform.apply(stopping.terms)
    observed = labels(stopping.outcome)
    normalizer = stopping.weights
    tensors = initialize(transform.prior, inputs.shape[1], nonlinear)
    rng = np.random.Generator(np.random.PCG64(20261228))
    optimizer = Adam(tensors)
    best = None
    curve = []
    for epoch in range(1, EPOCHS+1):
        order = rng.permutation(len(inputs))
        rate = .004 if epoch <= 20 else .002 if epoch <= 30 else .001
        for i in range(0, len(inputs), BATCH):
            rows = order[i:i+BATCH]
            derivatives = gradient(inputs[rows], targets[rows], weights[rows], tensors)
            optimizer.advance(tensors, derivatives, rate)
        _, logits = forward(validation, tensors)
        loss = float(np.average(cross_entropy(distribution(logits), observed), weights=normalizer))
        if not np.isfinite(loss):
            raise ValueError(f"Unusable model at epoch {epoch}")
        if best is None or loss < best[0]:
            best = (loss, epoch, [a.copy() for a in tensors])
        key = "tanh" if nonlinear else "linear"
        curve.append(dict(method=key, epoch=epoch, rate=rate, stopping_loss=loss))
        if epoch == 1 or epoch % 6 == 0:
            print(key, epoch, "stopping loss", f"{loss:.9f}", flush=True)
    return best[1], best[2], curve
