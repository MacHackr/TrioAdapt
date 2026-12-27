"""Recompute the selection from every original count, without a Swift build or the raw cache."""
from __future__ import annotations

import csv
import gzip
import io
import json

from forecast_freeze import integer
from forecast_search import COUNTS, FIELDS
from fork_runner import table
from meal_runner import OUTPUT, TZ, digest, identity
from meal_search import BASE, CANDIDATES, COLUMNS, HISTOGRAMS, MATRIX, flatten, verify, rank_all


def decode(raw):
    stream = csv.DictReader(io.StringIO(raw.decode("utf8")))
    if tuple(stream.fieldnames or ()) != COLUMNS:
        raise ValueError("Unexpected columns")
    results = {}
    for c in CANDIDATES:
        cells = []
        for _ in MATRIX:
            row = next(stream, None)
            if row is None or None in row or None in row.values() or (row["arm"], integer(row["index"])) != c:
                raise ValueError("Missing or incorrectly ordered candidate")
            summary = {k: row[k] for k in FIELDS}
            for k in ("subject", "seed", *COUNTS):
                summary[k] = integer(summary[k])
            levels = {name: [integer(row[f"{name}_{i}"]) for i in range(4)] for name in HISTOGRAMS}
            cells.append({"summary": summary, **levels})
        result = dict(name=c[0], index=c[1], rows=cells)
        results[c] = verify(result, c, results.get(BASE))
    if next(stream, None) is not None:
        raise ValueError("Unexpected extra rows")
    if raw != table([row for c in CANDIDATES for row in flatten(c, results[c])], COLUMNS):
        raise ValueError("Unexpected source representation")
    return results


def reproduce(binary_hash, folder=OUTPUT):
    summary = json.loads((folder/"manifest.json").read_bytes())
    raw = gzip.decompress((folder/"measurements.csv.gz").read_bytes())
    if (summary["inputs"] != identity(binary_hash) or summary["tz"] != TZ
            or summary["uncompressed_sha256"] != digest(raw)):
        raise ValueError("Incorrect manifest or measurement hash")
    results = decode(raw)
    ranking, preferred = rank_all(results)
    archived = (folder/"ranking.csv").read_bytes()
    if archived != table(ranking) or summary["ranking_sha256"] != digest(archived):
        raise ValueError("Published ranking does not reproduce from per-case measurements")
    n = len(MATRIX)
    feasible = sum(r["priority"] == "0" and r["arm"] == "memory" for r in ranking)
    if (summary["measurements"] != n*len(results) or summary["cells_per_variant"] != n
            or summary["variants"] != len(results) or summary["selected"] != preferred["index"]
            or summary["memory_zero_priority"] != feasible):
        raise ValueError("Incorrect verdict or counts")
    return results, preferred
