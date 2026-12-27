"""Reproduce the two TA-09 rankings, their group thresholds and the portable Swift integer coefficients."""
from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path
import platform
import warnings

import numpy as np
import scipy
import sklearn
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

from fork_runner import publish, table
from notice import (TRAIN, CALIBRATION, DIRECTIONS, CONTROLLERS, EARLY, FAMILIES, NAMES, WIDTH, design, digest)
from notice_capture import OUT, SWIFT, load
from notice_model import SCALE, bound, calibrate, invite, rank

SOURCE = SWIFT / "Generated/NoticeRanks.swift"
CAPTURE = "0cd3d165007f41c71491c9f2618f5e6111963d2367970e318d23d6b3f929bb93"
HERE = Path(__file__).parent
VERSIONS = dict(numpy="2.3.5", scipy="1.17.0", sklearn="1.8.0", python="3.12.14")
OPTIONS = dict(C=1., solver="lbfgs", tol=1e-8, max_iter=10000)


def provenance():
    versions = dict(numpy=np.__version__, scipy=scipy.__version__, sklearn=sklearn.__version__,
                    python=platform.python_version())
    if versions != VERSIONS:
        raise ValueError(f"Expected {VERSIONS}, got {versions}")
    rows, meta = load()
    if meta["binary_sha256"] != CAPTURE:
        raise ValueError("Not the frozen TA-09 collection binary")
    paths = [HERE / name for name in ("NOTICE.md", "notice_capture.py", "notice.py")]
    paths.extend(SWIFT / "Generated" / name for name in ("MealTrees.swift", "ForecastSelection.swift", "MealSelection.swift"))
    if meta["inputs"] != {p.name: digest(p.read_bytes()) for p in paths}:
        raise ValueError("Changed capture inputs")
    paths += [HERE / "notice_fit.py", HERE / "notice_model.py", OUT / "capture.json",
              SWIFT / "Control/NoticeInput.swift", SWIFT / "NoticeCapture.swift"]
    return rows, dict(capture=meta["uncompressed_sha256"], versions=versions,
                      inputs={p.name: digest(p.read_bytes()) for p in paths}, options=OPTIONS,
                      scaling=SCALE, features=list(NAMES))


def fit(rows, direction):
    if direction not in DIRECTIONS or not rows or any(x.seed not in TRAIN or not x.open for x in rows):
        raise ValueError("Use only eligible development days for fitting")
    inputs = np.array([x.vector for x in rows], dtype=np.float64)
    labels = np.array([int(x.event == direction) for x in rows], dtype=np.int64)
    if inputs.shape != (len(rows), WIDTH) or set(labels) != {0, 1}:
        raise ValueError("Require both classes and all columns")
    with threadpool_limits(limits=1), warnings.catch_warnings():
        warnings.simplefilter("error", ConvergenceWarning)
        transform = StandardScaler()
        features = transform.fit_transform(inputs)
        regression = LogisticRegression(**OPTIONS).fit(features, labels)
        weights = regression.coef_[0] / transform.scale_
        intercept = regression.intercept_[0] - weights @ transform.mean_
        row = dict(intercept=int(round(intercept*SCALE)), weights=[int(round(x*SCALE)) for x in weights])
        maximum = bound(row)
        restored = np.array([rank(row, x.vector)/SCALE for x in rows])
        distance = np.abs(regression.decision_function(features) - restored)
        if not np.all(distance <= (1 + inputs.sum(axis=1))/(2*SCALE) + 1e-9):
            raise ValueError("Unexplained floating point difference after quantization")
        return row, dict(n=len(rows), positives=int(labels.sum()), iterations=int(regression.n_iter_[0]),
                         max_error=float(distance.max()), worst_int64_bound=maximum)


def describe(items, models):
    counts = dict(total=len(items), invited=0, automatic=0, locked=0, without_edit=0,
                  up=0, down=0, missed_up=0, missed_down=0)
    for x in items:
        _, yes = invite(models, x.vector, x.locked, x.insufficient)
        counts["invited"] += int(yes)
        counts["automatic"] += int(x.insufficient and not x.locked)
        counts["locked"] += int(x.locked)
        if x.event in DIRECTIONS:
            counts[x.event] += 1
            counts["missed_"+x.event] += int(not yes)
        else:
            counts["without_edit"] += int(yes)
    return counts


def reproduce():
    rows, info = provenance()
    fitting = [x for x in rows if x.seed in TRAIN and x.open]
    tuning = [x for x in rows if x.seed in CALIBRATION]
    models, diagnostics, clusters = {}, {}, []
    for direction in DIRECTIONS:
        model, summary = fit(fitting, direction)
        cutoff, family, groups = calibrate(tuning, model, direction)
        models[direction] = {**model, "threshold": cutoff}
        bound(models[direction])
        diagnostics[direction] = dict(fit=summary, calibration=family)
        clusters.extend(groups)
    details = []
    for source, keys in (("train", TRAIN), ("calibration", CALIBRATION)):
        for family in FAMILIES:
            for controller in CONTROLLERS:
                items = [x for x in rows if x.seed in keys and x.family == family and x.controller == controller]
                counts = describe(items, models)
                details.append(dict(source=source, family=family, controller=controller, **counts))
    info.update(models=models, diagnostics=diagnostics, on_daily_worlds=details, examples=len(rows))
    return rows, info, clusters


def swift(models):
    lines = ["// Generated by Research/Study/notice_fit.py. TA-09 scheduling in synthetic worlds only.",
             "extension TrioAdapt.NoticeModel {", "    static let selected = Self("]
    for i, direction in enumerate(DIRECTIONS):
        model = models[direction]
        threshold = "nil" if model["threshold"] is None else str(model["threshold"])
        lines += [f"        {direction}: Rank(", f"            intercept: {model['intercept']},", "            weights: ["]
        for j in range(0, WIDTH, 6):
            lines.append("                " + ", ".join(map(str, model["weights"][j:j+6])) + ("," if j+6 < WIDTH else ""))
        lines += ["            ],", "            threshold: " + threshold, "        )" + ("," if i == 0 else "")]
    return ("\n".join([*lines, "    )", "}", ""])).encode()


def parity(path, rows, models):
    checks = iter(rows)
    with path.open("w") as stream, gzip.open(OUT / "daily.jsonl.gz") as cases:
        for (person, seed, scenario), line in zip(design(), cases, strict=True):
            pair = json.loads(line)
            for controller in CONTROLLERS:
                for day, obs in enumerate(pair[controller], start=1):
                    sample = next(checks)
                    if sample.group != (person, seed, scenario) or sample.day != day or sample.controller != controller:
                        raise ValueError("Changed example order")
                    values = [x if x is not None else -1 for x in obs["readings"][:EARLY]]
                    ranks, flag = invite(models, sample.vector, sample.locked, sample.insufficient)
                    row = [int(sample.locked), *values, *sample.vector, *ranks, int(flag)]
                    stream.write(",".join(map(str, row)) + "\n")
        if next(checks, None) is not None:
            raise ValueError("Unverified input rows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--parity", type=Path)
    args = parser.parse_args()
    rows, details, clusters = reproduce()
    generated = swift(details["models"])
    groups = table(clusters)
    details.update(source_sha256=digest(generated), groups_sha256=digest(groups))
    outputs = {SOURCE: generated, OUT / "groups.csv": groups,
               OUT / "ranking.json": (json.dumps(details, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()}
    for path, data in outputs.items():
        if args.write:
            publish(path.parent, path.name, data)
        if path.read_bytes() != data:
            raise ValueError(f"Frozen output mismatch: {path.name}")
    if args.parity:
        parity(args.parity, rows, details["models"])
    print("Verified", len(rows), "daily opportunity records,", len(clusters), "direction-specific groups")
    print("Ranking thresholds", [details["models"][key]["threshold"] for key in DIRECTIONS])


if __name__ == "__main__":
    main()
