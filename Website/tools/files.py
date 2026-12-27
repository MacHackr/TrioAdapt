"""Read the released evidence from a checkout. All paths are relative to the project repository."""
from __future__ import annotations

import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import math

SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
RESULTS = ROOT / "Research/Results"
RESOURCES = ROOT / "Trio/Resources"
DEST = SITE / "data"
SCENARIOS = ("up", "down", "pulseUp", "pulseDown", "stable")
POLICIES = ("standard", "fixed")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return sha256(data).hexdigest()


def read(path):
    require(not path.is_symlink() and path.is_file() and ".partial." not in path.name, f"Unavailable: {path}")
    return path.read_bytes()


def rows(path):
    reader = csv.DictReader(io.StringIO(read(path).decode("utf-8"), newline=""))
    data = list(reader)
    require(data and all(None not in x and None not in x.values() for x in data), f"Invalid rows: {path}")
    return data


def number(raw):
    value = float(raw)
    require(math.isfinite(value), "Nonfinite metric")
    return int(value) if value.is_integer() else value


def encode(value):
    # Escape the script delimiter even in the optional single-file version.
    return json.dumps(value, separators=(",", ":"), ensure_ascii=True, sort_keys=True,
                      allow_nan=False).replace("<", "\\u003c")


def deliver(name, variable, value, *, write=False, dest=DEST):
    data = ("window."+variable+" = "+encode(value)+";\n").encode()
    file = dest / name
    require(not file.is_symlink(), "Refuse symlink")
    if write:
        dest.mkdir(exist_ok=True, parents=True)
        file.write_bytes(data)
    require(read(file) == data, f"Run the documented generation command for {file}")
    print(name, len(data), sha(data))
