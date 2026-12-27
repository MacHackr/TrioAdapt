"""Verify the synthetic TA-10 archive, exposing only a whitelist of fields to the classifier."""
from __future__ import annotations

from dataclasses import dataclass
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

from prefix import sha, TZ
from prefix_series import encode
from regime_audit import SUBJECTS, FIELDS, QUANTA, STEPS, design
from regime_runner import COLUMNS, GROUPS, TARGET, planned

HERE = Path(__file__).parent
ORIGINAL = "a0675fddac951bf1989f476bbbb101559b093f06c022d3eecbb70dae09d698f9"
GRID = np.arange(-5, 6, dtype=np.float64) * .12


def check_hashes(group, output):
    stem = output / (group+"-manifest.json")
    data = json.loads(stem.read_bytes())
    original = output.resolve() == TARGET.resolve()
    if original and data["binary_sha256"] != ORIGINAL:
        raise ValueError("Unexpected archived TA-10 historical executable")
    assignments = [design(*item) for item in planned(group)]
    names = ("regime_audit.py", "regime_runner.py", "metrics.py", "REGIMES.md", "sensor_runner.py")
    if data["inputs"] != {n: sha((HERE/n).read_bytes()) for n in names}:
        raise ValueError("Archive was made with a different development plan or computation")
    if (data["group"] != group or data["seeds"] != list(GROUPS[group]) or data["subjects"] != list(SUBJECTS)
            or data["feature_scale"] != QUANTA or data["log_scale"] != 10**8 or data["tz"] != TZ
            or data["histories"] != len(assignments) or data["design_sha256"] != sha(encode(assignments))):
        raise ValueError("Different simulation assignments or column scales")
    headers = output / (group+"-sources.csv")
    blocks = output / (group+"-hours.csv.gz")
    if data["sources_sha256"] != sha(headers.read_bytes()) or data["blocks_sha256"] != sha(gzip.decompress(blocks.read_bytes())):
        raise ValueError("Changed source or observation table")
    return data, headers, blocks, assignments


@dataclass
class Archive:
    group: str
    receipt: dict
    sources: pd.DataFrame
    blocks: pd.DataFrame
    eligible: np.ndarray

    @property
    def terms(self):
        return self.blocks.loc[self.eligible, list(FIELDS)].to_numpy(dtype=np.int64, copy=True, na_value=0)

    @property
    def outcome(self):
        return self.blocks["target"].to_numpy(dtype=np.float64)[self.eligible]/10**8

    @property
    def subjects(self):
        return self.blocks["subject"].to_numpy(dtype=np.int64)[self.eligible]

    @property
    def weights(self):
        return family_weights(self.subjects)


def family_weights(subjects):
    family = np.asarray(subjects) <= 2
    sim = family.sum()
    hov = len(family) - sim
    if not sim or not hov:
        raise ValueError("Both model families are required")
    return np.where(family, len(family)/(2*sim), len(family)/(2*hov))


def validate(group, receipt, sources, blocks, assignments):
    if (sources[list(assignments[0])].to_dict("records") != assignments or
            len(sources) != len(planned(group)) or len(blocks) != receipt["blocks"] or
            len(blocks) != len(sources)*len(STEPS) or tuple(blocks.columns) != COLUMNS):
        raise ValueError("Unexpected assignments, observations or schema")
    for field in ("subject", "seed"):
        if not np.array_equal(blocks[field], np.repeat(sources[field].to_numpy(), len(STEPS))):
            raise ValueError(f"{field} at a wrong landmark")
    if not np.array_equal(blocks.step, np.tile(STEPS, len(sources))):
        raise ValueError("Missing or repeated landmark")
    counts = blocks["count"].to_numpy()
    valid = counts >= 8
    if (not np.all((0 <= counts) & (counts <= 12)) or valid.sum() != receipt["eligible"] or
            not np.array_equal(valid.reshape(-1, len(STEPS)).sum(axis=1), sources.eligible)):
        raise ValueError("Inconsistent observed hours")
    for field in COLUMNS:
        values = blocks[field].to_numpy()
        if field in FIELDS:
            if not np.array_equal(np.isnan(values), ~valid):
                raise ValueError(f"{field}: fabricated or missing data")
            values = values[valid]
            if np.any(np.abs(values) > 12*QUANTA):
                raise ValueError(f"{field}: out of bounds")
        if not np.all(np.isfinite(values)) or not np.array_equal(values, np.rint(values)):
            raise ValueError(f"Incorrect integer encoding in {field}")
    return Archive(group, receipt, sources, blocks, valid)


def read(group, output=TARGET):
    receipt, headers, data, assignments = check_hashes(group, output)
    return validate(group, receipt, pd.read_csv(headers), pd.read_csv(data), assignments)


def labels(y):
    """Barycentric soft labels. At the edges all mass goes to the nearest point."""
    position = np.clip(np.asarray(y, dtype=np.float64)/.12+5, 0, len(GRID)-1)
    if position.ndim != 1 or not np.isfinite(position).all():
        raise ValueError("Expected a finite vector")
    lo = position.astype(np.int64)
    where = np.arange(len(y))
    out = np.zeros((len(y), len(GRID)), dtype=np.float64)
    out[where, lo] = 1 - (position-lo)
    out[where, np.minimum(lo+1, len(GRID)-1)] += position-lo
    return out


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=GROUPS)
    parser.add_argument("--source", type=Path, default=TARGET)
    args = parser.parse_args()
    archive = read(args.group, args.source)
    print(archive.group, archive.terms.shape, "valid of", len(archive.blocks), "hours")
    print("class mass", np.average(labels(archive.outcome), axis=0, weights=archive.weights))
