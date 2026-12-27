"""Independent scalar Swift vs vectorized TA-10a checks of all joint cells and derived signals."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from campaign import ROOT
from fork_runner import publish
from prefix import sha
from prefix_series import encode
from regime_filter import CELLS, likelihood, parameters_by_case, run, summarize
from regime_select import OUTPUT, GENERATED, SWIFT, selected, prerequisites
from regime_table import read, TARGET

CODE = SWIFT / "Control/RegimePosterior.swift"
SUPPORT = ROOT / "Research/Support/RegimeStateParity.swift"


def compile_check(path, source=GENERATED):
    subprocess.run(["swiftc", "-O", "-parse-as-library", str(CODE),
                    str(source), str(SUPPORT), "-o", str(path)], check=True)


def check(program, p, count, logits, prior, edits, method):
    n, t = count.shape
    if edits.dtype != np.int64 or edits.shape != count.shape or logits.shape != (*count.shape, 11):
        raise ValueError("Invalid parity matrix")
    fields = np.concatenate((count[..., None], edits[..., None], logits), axis=-1)
    payload = prior.astype("<i8").tobytes()+fields.astype("<i8").tobytes()
    process = subprocess.run([program, str(n), str(t), method], input=payload, stdout=subprocess.PIPE, check=True)
    observed = np.frombuffer(process.stdout, dtype="<f8").reshape(n, t, CELLS+8)
    posterior = run(p, count, likelihood(count, logits, prior, edits/10**8), method)
    measures = summarize(posterior)
    mass = measures["probability"]
    values = np.stack((measures["bias"], measures["change"], measures["sd"], mass[..., :3].sum(-1),
                       mass[..., 3], mass[..., 4:].sum(-1), measures["brief"], measures["sustained"]), axis=-1)
    joint = posterior.reshape(n, t, CELLS)
    delta = np.abs(joint-observed[..., :CELLS])
    error = np.abs(values-observed[..., CELLS:])
    if not np.all(delta <= 1e-9) or not np.all(error <= 1e-9):
        raise ValueError(f"{method}: differences {delta.max()} in joint mass, {error.max()} in estimates")
    return dict(method=method, hours=int(count.size), cell_count=delta.size, estimates=error.size,
                largest_cell_error=float(delta.max()), largest_summary_error=float(error.max()),
                input_sha256=sha(payload))


def runs(program, p, count, logits, prior):
    edits = np.zeros_like(count, dtype=np.int64)
    results = [check(program, p, count, logits, prior, edits, method) for method in ("joint", "long", "zero")]
    # Known relative profile changes are synthetic perturbations of the decoder, no new glucose claim.
    edits[:, 24:72] = round(np.log(1.1)*10**8)
    edits[:, 72:96] = round(np.log(.8)*10**8)
    edits[:, 112:136] = round(np.log(1.3)*10**8)
    edits[:, 160:] = round(np.log(.7)*10**8)
    modified = count.copy()
    modified[:, 46:52] = 0
    modified[:, 92:96] = 7
    altered = check(program, p, modified, logits, prior, edits, "joint")
    altered["method"] = "joint-edits-missing"
    results.append(altered)
    return results


def execute(group):
    classifier, p = prerequisites(), selected()
    data = read(group)
    count, logits = parameters_by_case(data, classifier)
    with TemporaryDirectory() as work:
        program = Path(work)/"temporal"
        compile_check(program)
        result = runs(program, p, count, logits, classifier.logPrior)
    paths = (CODE, SUPPORT, GENERATED, Path(__file__), TARGET/(group+"-manifest.json"), OUTPUT/"parameters.json")
    return dict(group=group, inputs={path.name: sha(path.read_bytes()) for path in paths}, tolerance=1e-9, cases=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=("calibration", "test"))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    checks = execute(args.group)
    name = args.group+"-parity.json"
    if args.write:
        publish(OUTPUT, name, encode(checks))
    if (OUTPUT/name).read_bytes() != encode(checks):
        raise ValueError("Inconsistent state reconstruction")
    for item in checks["cases"]:
        print(item["method"], item["cell_count"], "cells", item["largest_cell_error"], item["largest_summary_error"])
