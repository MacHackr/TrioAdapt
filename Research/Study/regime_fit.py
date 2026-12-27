"""Reproduce the two TA-10 fits, retain all stopping scores and check the integer realization."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys

import numpy as np

from campaign import ROOT
from fork_runner import publish, table
from prefix import sha
from prefix_series import encode
from regime_audit import SHAPES, SOURCES, NOISE, STEPS
from regime_network import Transform, distribution, forward, labels, metrics, train
from regime_portable import Portable, S, divide
from regime_table import FIELDS, QUANTA, TARGET, read

HERE = Path(__file__).parent
SWIFT = ROOT / "Trio/Sources/APS/TrioAdapt"
GENERATED = SWIFT / "Generated/RegimeWeights.swift"


def verify_environment():
    if np.__version__ != "2.3.5" or sys.version_info[:2] != (3, 12):
        raise ValueError("Archived training uses Python 3.12 and NumPy 2.3.5")
    if os.getenv("OPENBLAS_NUM_THREADS") != "1" or os.getenv("OMP_NUM_THREADS") != "1":
        raise ValueError("Set OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 before importing NumPy")


def identities():
    names = ("REGIME_FIT.md", "regime_table.py", "regime_network.py", "regime_portable.py", "regime_fit.py")
    files = [HERE/name for name in names] + [SWIFT / "Control/RegimeEvidence.swift"]
    return {f.name: sha(f.read_bytes()) for f in files}


def subgroups(data):
    all_indices = np.ones(len(data.subjects), dtype=bool)
    yield "overall", "all", all_indices
    yield "model", "simglucose", data.subjects <= 2
    yield "model", "hovorka", data.subjects > 2
    for name, levels in (("shape", SHAPES), ("history", SOURCES), ("signal", NOISE)):
        feature = data.sources[name].to_numpy()
        for level in levels:
            yield name, level, np.repeat(feature == level, len(STEPS))[data.eligible]


def diagnostics(data, transform, linear, network, integer):
    x = data.terms
    y, weights = data.outcome, data.weights
    scaled = transform.apply(x)
    constant = np.broadcast_to(transform.prior, (len(x), len(transform.prior)))
    simple = distribution(forward(scaled, linear)[1])
    raw = forward(scaled, network)[1]
    neural = distribution(raw)
    logits = integer.evaluate(x)
    fixed = distribution(logits/S)
    methods = [("frequency", constant), ("linear", simple), ("tanh", neural), ("integer", fixed)]
    rows = []
    summary = {}
    for axis, level, idx in subgroups(data):
        if not idx.any():
            raise ValueError(f"{axis}/{level}: empty subgroup")
        for model, p in methods:
            result = metrics(p[idx], y[idx], weights[idx])
            rows.append(dict(group=data.group, split=axis, level=level, method=model, hours=int(idx.sum()), **result))
            if axis == "overall":
                summary[model] = result
    delta = summary["integer"]["cross_entropy"] - summary["tanh"]["cross_entropy"]
    if delta > .001:
        raise ValueError(f"{data.group}: quantization lost {delta} nats")
    comparison = dict(hours=len(x), results=summary, loss_increase=delta,
                      largest_logit_change=float(np.max(np.abs(raw-logits/S))),
                      largest_probability_change=float(np.max(np.abs(fixed-neural))),
                      largest_feature_change=float(np.max(np.abs(scaled-np.clip(
                          divide(integer.gain*x+integer.offset, 10**6)/S, -5., 5.)))),
                      logits_sha256=sha(logits.astype("<i8").tobytes()))
    return rows, comparison


def train_and_report(fit, stop):
    if (fit.group, stop.group) != ("fit", "stopping"):
        raise ValueError("Only the prespecified training divisions can be used here")
    if fit.receipt["binary_sha256"] != stop.receipt["binary_sha256"]:
        raise ValueError("Multiple simulation builds")
    before = identities()
    transform = Transform.from_samples(fit.terms, labels(fit.outcome), fit.weights)
    first, linear, line = train(transform, fit, stop, False)
    second, network, curve = train(transform, fit, stop, True)
    integer = Portable.from_model(transform, network)
    model = encode(integer.as_dict())
    swift = integer.swift()
    checks, estimates = {}, []
    for group in (fit, stop):
        rows, summary = diagnostics(group, transform, linear, network, integer)
        checks[group.group] = summary
        estimates.extend(rows)
    series = table(line+curve)
    measures = table(estimates)
    summary = dict(source_hashes=before, manifests={d.group: sha(encode(d.receipt)) for d in (fit, stop)},
                   epochs={"linear": first, "tanh": second}, prior=transform.prior.tolist(),
                   center=transform.mean.tolist(), scale=transform.scale.tolist(),
                   selected_fields=list(FIELDS), feature_scale=QUANTA,
                   swift_sha256=sha(swift), table_sha256=sha(model), diagnostics=checks,
                   estimates_sha256=sha(measures), curves_sha256=sha(series))
    if before != identities():
        raise ValueError("Training files changed during the experiment")
    return {"epochs.csv": series, "indicators.csv": measures, "classifier.json": model,
            "fit-report.json": encode(summary)}, swift


def save(path, data, write):
    if write:
        path.parent.mkdir(parents=True, exist_ok=True)
        publish(path.parent, path.name, data)
    if path.read_bytes() != data:
        raise ValueError(f"Inconsistent fit output {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=TARGET)
    parser.add_argument("--output", type=Path, default=TARGET)
    parser.add_argument("--swift", type=Path, default=GENERATED)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    verify_environment()
    if args.source.resolve() != TARGET.resolve() and (
            args.output.resolve() == TARGET.resolve() or args.swift.resolve() == GENERATED.resolve()):
        parser.error("Use separate destinations for a new build")
    result, swift = train_and_report(read("fit", args.source), read("stopping", args.source))
    save(args.swift, swift, args.write)
    for name, data in result.items():
        save(args.output/name, data, args.write)
    print("Classifier", sha(result["classifier.json"]), "Swift", sha(swift))


if __name__ == "__main__":
    main()
