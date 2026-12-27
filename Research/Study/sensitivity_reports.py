"""Rebuild TA-10c stress post-event summaries without writing in the single-case TA-01 cache."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

from campaign import BUILD
from fork_runner import publish
from prefix import sha
from prefix_series import encode
from regime_contrasts import DEST, RAW, generate
from regime_freeze import frozen
from sensitivity_batch import OUTPUT, WORK


def check(root=BUILD, write=False):
    """Reuse the frozen analysis via its public cache argument. The temporary root contains no other trials."""
    path = root/WORK/"stress"
    evidence = json.loads((OUTPUT/"stress-trio-history.json").read_bytes())
    if (evidence["measurements_sha256"] != sha((OUTPUT/"stress-trio.csv").read_bytes())
            or evidence["series_sha256"] != sha((path/"series.json").read_bytes())
            or evidence["controls_sha256"] != sha((OUTPUT/"stress-controls.json").read_bytes())):
        raise ValueError("Incomplete or changed sensitivity evidence")
    if len(evidence["followup"]) != 2 or len(evidence["batches"]) != 16:
        raise ValueError("Required independent controls are absent")
    response = frozen()
    with tempfile.TemporaryDirectory() as work:
        staging = Path(work)
        (staging/RAW["stress"]).symlink_to(path.resolve(), target_is_directory=True)
        results = generate("stress", response, True, cache=staging)
    if write:
        DEST.mkdir(exist_ok=True, parents=True)
    for name, blob in results.items():
        if write:
            publish(DEST, name, blob)
        if (DEST/name).read_bytes() != blob:
            raise ValueError(f"{name}: recovery differs")
    if results != generate("stress", response, True):
        raise ValueError("Archived and reconstructed recovery differ")
    return sha(encode({name: sha(blob) for name, blob in results.items()}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    print(check(args.root, args.write))
