"""Verify every integer logit in Swift, including the exact generated Swift tensor file."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np

from campaign import ROOT
from fork_runner import publish
from prefix import sha
from prefix_series import encode
from regime_fit import identities, GENERATED, SWIFT
from regime_portable import Portable
from regime_table import read, TARGET, FIELDS

PROGRAM = ROOT/"Research/Support/RegimeParity.swift"


def verify_model(output=TARGET, swift=GENERATED):
    report = json.loads((output/"fit-report.json").read_bytes())
    if report["source_hashes"] != identities() or report["selected_fields"] != list(FIELDS):
        raise ValueError("Method or feature list differs from the original classification experiment")
    archive = (output/"classifier.json").read_bytes()
    model = Portable.from_data(json.loads(archive))
    if (sha(archive) != report["table_sha256"] or sha(model.swift()) != report["swift_sha256"]
            or model.swift() != swift.read_bytes()):
        raise ValueError("Different integer tensors or Swift classifier")
    for group in ("fit", "stopping"):
        if (sha((output/(group+"-manifest.json")).read_bytes()) != report["manifests"][group] or
                report["diagnostics"][group]["loss_increase"] > .001):
            raise ValueError("Inconsistent experimental inputs or insufficient integer accuracy")
    for name, key in (("indicators.csv", "estimates_sha256"), ("epochs.csv", "curves_sha256")):
        if sha((output/name).read_bytes()) != report[key]:
            raise ValueError("Altered classifier measurements")
    return model, report


def payload(terms, logits):
    if (terms.dtype != np.int64 or logits.dtype != np.int64 or terms.shape != (len(terms), 25)
            or logits.shape != (len(terms), 11) or len(terms) == 0):
        raise ValueError("Malformed observations")
    matrix = np.column_stack((terms, logits))
    if np.any(matrix > np.iinfo(np.int32).max) or np.any(matrix < np.iinfo(np.int32).min):
        raise ValueError("Values outside the parity format")
    return matrix.astype("<i4").tobytes()


def compile_check(path, swift):
    subprocess.run(["swiftc", "-O", "-parse-as-library", str(SWIFT/"Control/RegimeEvidence.swift"),
                    str(swift), str(PROGRAM), "-o", str(path)], check=True)


def check(binary, terms, logits):
    blob = payload(terms, logits)
    subprocess.run([binary, str(len(terms))], input=blob, check=True)
    return dict(observations=len(terms), logits=logits.size, payload_sha256=sha(blob))


def parity(output, swift):
    model, report = verify_model(output, swift)
    result = dict(method_sha256=sha(Path(__file__).read_bytes()), verifier_sha256=sha(PROGRAM.read_bytes()),
                  swift_sha256=report["swift_sha256"], report_sha256=sha((output/"fit-report.json").read_bytes()))
    with TemporaryDirectory() as work:
        binary = Path(work)/"parity"
        compile_check(binary, swift)
        for group in ("fit", "stopping"):
            archive = read(group, output)
            terms = archive.terms
            logits = model.evaluate(terms)
            expected = report["diagnostics"][group]
            if (sha(logits.astype("<i8").tobytes()) != expected["logits_sha256"] or
                    len(terms) != archive.receipt["eligible"] or len(terms) != expected["hours"]):
                raise ValueError(f"{group}: changed prediction or incomplete observations")
            result[group] = check(binary, terms, logits)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=TARGET)
    parser.add_argument("--swift", type=Path, default=GENERATED)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    receipt = encode(parity(args.source, args.swift))
    if args.write:
        publish(args.source, "parity.json", receipt)
    if (args.source/"parity.json").read_bytes() != receipt:
        raise ValueError("Changed parity receipt")
    print("Transfer verified", sha(receipt))
