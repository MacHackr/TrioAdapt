"""Verify the frozen TA-07 fork table, fit the declared models and validate a portable integer representation."""
from __future__ import annotations

import argparse
import csv
import gzip
from hashlib import sha256
import io
import json
from pathlib import Path
import platform
import re

import numpy as np
import sklearn
from sklearn.ensemble import RandomForestRegressor

from campaign import ROOT, write_atomic
from fork_runner import OUTPUT, inputs
from meal_forks import FIELDS, HORIZON, OUTCOMES, action, matrix
from meal_memory import FEATURES
from metrics import LENGTH

SWIFT = ROOT / "Trio/Sources/APS/TrioAdapt/Generated/MealTrees.swift"
STUDY = Path(__file__).parent
BINARY = "53c4e03189f9de1f4fa0c99cf12e40c811dfe1faa2767ec8783f7e980371c53c"
TREES = 48
DEPTH = 7
SCALE = 1000
OPTIONS = dict(n_estimators=TREES, max_depth=DEPTH, min_samples_leaf=64, max_features=.75,
               criterion="squared_error", bootstrap=True, random_state=20261227, n_jobs=1)
GROUPS = (("current", 3), ("memory", len(FEATURES)))
SOURCES = ("subject", "seed", "scenario", "source_sha256", "evidence_sha256",
           "complete", "incomplete", "excluded_steps")


def digest(raw):
    return sha256(raw).hexdigest()


def read_csv(data, columns):
    reader = csv.DictReader(io.StringIO(data.decode("utf8")))
    if tuple(reader.fieldnames or ()) != columns:
        raise ValueError("Unexpected columns")
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("Malformed row")
        yield row


def verify_identity(folder, binary=None):
    info = json.loads((folder/"manifest.json").read_bytes())
    # The historical executable is identified by its recorded digest. A new measurement
    # requires its own separate folder and an explicit path to that rebuilt executable.
    if binary is None:
        dependencies = ("FORKS.md", "../Model/MEAL_MEMORY.md", "meal_forks.py",
                        "meal_memory.py", "fork_runner.py", "sensor_runner.py", "metrics.py")
        checked = {Path(p).name: digest((STUDY/p).read_bytes()) for p in dependencies}
        checked["trio-study"] = BINARY
    else:
        if folder.resolve() == OUTPUT.resolve() or binary.name != "trio-study":
            raise ValueError("Use a separate folder for a rebuild")
        checked = inputs(binary)
    if info["inputs"] != checked or info["tz"] != "Europe/Berlin":
        raise ValueError("Study sources or measurement program differ")
    labels = (folder/"sources.csv").read_bytes()
    data = gzip.decompress((folder/"decisions.csv.gz").read_bytes())
    if digest(labels) != info["sources_sha256"] or digest(data) != info["uncompressed_sha256"]:
        raise ValueError("The training tables do not match the manifest")
    return info, labels, data


def burdens(values):
    valid, outside, low, very, high, p_out, p_low, p_very, p_high, rescues = values
    if (any(v < 0 for v in values) or not valid <= HORIZON or rescues > HORIZON//6
            or not very <= low <= outside-high <= outside <= valid
            or not p_very <= p_low <= p_out-p_high <= p_out <= HORIZON):
        raise ValueError("Inconsistent observed, model or rescue counts")
    return (outside + p_out + high + p_high, low + p_low + 3*(very+p_very) + 6*rescues)


def targets(all_actions):
    if (len(all_actions) != 4 or len({v[0] for v in all_actions}) != 1
            or not 12 <= all_actions[0][0] <= HORIZON):
        raise ValueError("Missing or unpaired action exposure")
    base, *others = map(burdens, all_actions)
    return [weight*(new[i]-base[i]) for new in others for i, weight in enumerate((1, 3))]


def measurements(folder=OUTPUT, binary=None):
    info, labels, data = verify_identity(folder, binary)
    iterator = read_csv(data, FIELDS)
    x, y = [], []
    raw_hashes, evidence_hashes = set(), set()
    excluded = 0
    cases = matrix()
    for case, source in zip(cases, read_csv(labels, SOURCES), strict=True):
        identity = str(case.subject), str(case.seed), case.scenario
        if tuple(source[k] for k in SOURCES[:3]) != identity:
            raise ValueError("Wrong order of sources")
        for key, seen in (("source_sha256", raw_hashes), ("evidence_sha256", evidence_hashes)):
            if not re.fullmatch(r"[a-f0-9]{64}", source[key]) or source[key] in seen:
                raise ValueError("Invalid or repeated source")
            seen.add(source[key])
        count = int(source["complete"])
        late = [int(v) for v in source["excluded_steps"].split("|") if v]
        if (len(late) != int(source["incomplete"]) or late != sorted(set(late))
                or any(not LENGTH - HORIZON <= t < LENGTH for t in late)
                or count+len(late) != (18 if case.scenario == "unannounced" else 24)):
            raise ValueError("Missing events or unplanned exclusion")
        excluded += len(late)
        last = -1
        for _ in range(count):
            row = next(iterator, None)
            if row is None or tuple(row[k] for k in SOURCES[:3]) != identity:
                raise ValueError("Incomplete or reordered decision table")
            t = int(row["step"])
            if (not last < t < LENGTH - HORIZON or int(row["chosen"]) != action(case.subject, case.seed, t)
                    or not 0 < int(row["nominal_ticks"]) <= 300):
                raise ValueError("Wrong step, action or grid")
            last = t
            features = [int(row[k]) for k in FEATURES]
            if (features[0] != 0 and not 39 <= features[0] <= 400
                    or not 0 < features[1] <= 1000 or features[2] not in (0, 1)
                    or not 0 <= features[22] <= 5 or any(not -999 <= v <= 10000 for v in features)):
                raise ValueError("Feature range")
            x.append(features)
            y.append(targets([[int(row[f"a{a}_{k}"]) for k in OUTCOMES] for a in range(4)]))
    if (next(iterator, None) is not None or len(cases) != info["sources"]
            or info["excluded"] != excluded or len(x) != info["decisions"]
            or info["continuations"] != len(x)*4 or info["followup_ticks"] != len(x)*4*HORIZON):
        raise ValueError("Decision counts do not match")
    return np.asarray(x, dtype=np.int32), np.asarray(y, dtype=np.int32), info


def convert(tree):
    table = []
    for i, feature in enumerate(tree.feature):
        if feature < 0:
            node = np.rint(SCALE * tree.value[i, :, 0]).astype(np.int64).tolist()
        else:
            node = [int(feature), int(np.floor(tree.threshold[i])), int(tree.children_left[i]), int(tree.children_right[i])]
        table.append(node)
    return table


def predict(table, x):
    """Integer inference via independent vectorized tree traversal. Also return terminal node IDs."""
    matrix = np.zeros((len(table), 6), dtype=np.int64)
    for i, row in enumerate(table):
        if len(row) == 6:
            matrix[i] = row
            continue
        if len(row) != 4 or not 0 <= row[0] < x.shape[1] or not i < row[2] < row[3] < len(table):
            raise ValueError("Invalid branch")
        matrix[i] = [row[0], row[1], row[2], row[3], 0, 0]
    split = np.asarray([len(row) == 4 for row in table])
    terminal = np.zeros(len(x), dtype=np.int32)
    for _ in range(DEPTH):
        idx = np.flatnonzero(split[terminal])
        if not len(idx):
            break
        col, threshold, left, right = matrix[terminal[idx], :4].T
        terminal[idx] = np.where(x[idx, col] <= threshold, left, right)
    if split[terminal].any():
        raise ValueError("Non-terminal node at depth limit")
    return terminal, matrix[terminal]


def transfer(model, x):
    ensemble = []
    sums = np.zeros((len(x), 6), dtype=np.int64)
    for estimator in model.estimators_:
        table = convert(estimator.tree_)
        terminal, values = predict(table, x)
        if not np.array_equal(terminal, estimator.apply(x)):
            raise ValueError("Leaf mismatch after integer transfer")
        sums += values
        ensemble.append(table)
    error = float(np.abs(sums/(len(ensemble)*SCALE) - model.predict(x)).max())
    if not np.isfinite(error) or error > .0005001:
        raise ValueError(f"Unacceptable rounding error: {error}")
    return ensemble, sums, {
        "trees": len(ensemble), "nodes": sum(map(len, ensemble)),
        "checked_leaves": len(ensemble)*len(x), "max_rounding_error": error,
        "max_depth": max(t.get_depth() for t in model.estimators_),
        "prediction_sum_sha256": digest(sums.astype("<i8").tobytes()),
    }


def swift(tables):
    lines = ["// Generated from paired synthetic TA-07 outcomes by Research/Study/meal_forest.py.",
             "// Branches: feature, integer threshold, left, right. Leaves: six values in thousandths.",
             "extension TrioAdapt.MealForest {", '    static let archive = """', "    ["]
    for g, group in enumerate(tables):
        lines.append("    [")
        for i, tree in enumerate(group):
            suffix = "," if i+1 < len(group) else ""
            lines.append("    " + json.dumps(tree, separators=(",", ":")) + suffix)
        lines.append("    ]" + ("," if g+1 < len(tables) else ""))
    lines += ["    ]", '    """', "}", ""]
    return "\n".join(lines).encode()


def fit(folder, binary=None, parity=None):
    if sklearn.__version__ != "1.8.0":
        raise ValueError("Training protocol requires scikit-learn 1.8.0")
    x, y, training = measurements(folder, binary)
    tables, predictions = [], []
    metadata = {
        "training": training["uncompressed_sha256"], "selection_plan": digest((STUDY/"FORK_SELECTION.md").read_bytes()),
        "fit_source": digest(Path(__file__).read_bytes()), "features": FEATURES, "options": OPTIONS,
        "rows": len(x), "scale": SCALE, "versions": {
            "python": platform.python_version(), "numpy": np.__version__, "sklearn": sklearn.__version__,
        }
    }
    for name, count in GROUPS:
        inputs = x[:, :count]
        model = RandomForestRegressor(**OPTIONS).fit(inputs, y)
        table, sums, report = transfer(model, inputs)
        metadata[name] = report
        tables.append(table)
        predictions.append(sums)
        print(name, report, flush=True)
    source = swift(tables)
    metadata["swift_sha256"] = digest(source)
    if parity:
        np.savetxt(parity, np.hstack([x, *predictions]), delimiter=",", fmt="%d")
    return source, (json.dumps(metadata, indent=2, sort_keys=True)+"\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=OUTPUT)
    parser.add_argument("--binary", type=Path, help="Local rebuild for a separate, non-archival training folder")
    parser.add_argument("--swift", type=Path, default=SWIFT)
    parser.add_argument("--write", action="store_true", help="Write the first export. Never overwrite another fit")
    parser.add_argument("--parity", type=Path, help="Temporary integer vectors for checking Swift equivalence")
    args = parser.parse_args()
    source, report = fit(args.folder, args.binary, args.parity)
    for path, data in ((args.swift, source), (args.folder/"forest-audit.json", report)):
        if args.write and not path.exists():
            write_atomic(path, data)
        if path.read_bytes() != data:
            raise ValueError(f"{path} differs from the verified fit")
    print("Both fitted forests and the transfer audit reproduce exactly.")


if __name__ == "__main__":
    main()
