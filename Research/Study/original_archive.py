"""Lossless reference exports. Only final, complete tables can authorize an archive."""
from __future__ import annotations

import argparse
from collections import defaultdict
import gzip
from hashlib import sha256
import io
import json
import lzma
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory

from original_replay import DYNAMIC, FOLDERS, LENGTH, RESULTS, matrix, records, verify

HOME = RESULTS / "Originals"
WORK = RESULTS.parent / ".build"
FORMAT = "trioadapt-original-ustar-xz-1"
LIMIT = 1024 * 1024
SERIES = {plan+"-trio": (plan, "trio") for plan in FOLDERS}
SERIES.update({"primary-"+arm: ("primary", arm) for arm in DYNAMIC})
CACHES = {
    "pilot-trio": "pilot-oref", "primary-trio": "confirm", "model-trio": "confirm",
    "settings-trio": "sensitivity-reference/settings", "stress-trio": "sensitivity-reference/stress",
    "validation-trio": "validation", "cadence-trio": "cadence",
    "coordination-trio": "coordination-reference", "transfer-trio": "transfer-reference",
    "offset-trio": "offset-reference", "primary-logarithmic": "dynamic", "primary-sigmoid": "sigmoid",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def encode(info):
    return (json.dumps(info, sort_keys=True, indent=2)+"\n").encode()


def sha(payload):
    return sha256(payload).hexdigest()


def read(path):
    require(not path.is_symlink() and path.is_file(), f"Not a regular file: {path}")
    return path.read_bytes()


def group(rows):
    by_subject = defaultdict(list)
    for record in rows:
        by_subject[record.case.subject].append(record)
    return {f"{subject:03}.tar.xz": value for subject, value in sorted(by_subject.items())}


def member_name(record):
    name = record.case.key+".csv"
    require(0 < len(name) < 100 and name.isascii() and all(c.isalnum() or c in ".-_" for c in name)
            and not name.startswith("."), "Invalid case identifier")
    return name


def tar_bytes(pairs):
    """Plain CSV entries with no platform, account, extended attributes or varying time fields."""
    buf = io.BytesIO()
    names = set()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.USTAR_FORMAT) as stream:
        for record, payload in pairs:
            name = member_name(record)
            require(name not in names and 0 < len(payload) <= LIMIT, "Duplicate or oversized case")
            names.add(name)
            item = tarfile.TarInfo(name)
            item.mode = 0o644
            item.mtime = 0
            item.size = len(payload)
            stream.addfile(item, io.BytesIO(payload))
    require(names, "Empty reference archive")
    return buf.getvalue()


def extract(raw, expected):
    """No filesystem extraction. Reject aliases, non-regular entries, hidden data and surplus streams."""
    cap = len(expected)*(LIMIT+1024)+10240
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=128*LIMIT)
    data = decoder.decompress(raw, max_length=cap+1)
    require(decoder.eof and len(data) <= cap and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
            "Incomplete, oversized or noncanonical XZ stream")
    pairs = []
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:") as archive:
        for record in expected:
            item = archive.next()
            require(item is not None and item.name == member_name(record) and item.type == tarfile.REGTYPE
                    and 0 < item.size <= LIMIT, "Unexpected TAR member, order or size")
            payload = archive.extractfile(item).read()
            require(sha(payload) == record.fields["sha256"], f"{item.name}: different uncompressed trace")
            pairs.append((record, payload))
        require(archive.next() is None, "Extra TAR members")
    require(tar_bytes(pairs) == data, "Unexpected TAR header or trailing bytes")
    return pairs


def write_pack(folder, rows, traces):
    def checked():
        for record in rows:
            payload = gzip.decompress(read(traces/(record.case.key+".csv.gz")))
            verify(record, payload)
            yield record, payload

    digest = lzma.compress(tar_bytes(checked()), format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64, preset=4)
    extract(digest, rows)
    with folder.open("xb") as stream:
        stream.write(digest)


def inputs(series):
    table, planned = matrix(*SERIES[series])
    path = RESULTS / table
    require(not path.is_symlink() and not path.with_suffix(".partial.csv").exists(),
            f"{series}: ambiguous or provisional series")
    verified, table_sha = records(path, planned)
    return table, table_sha, group(verified)


def receipt(series, table, table_sha, groups, folder):
    total = sum(len(rows) for rows in groups.values())
    require(sha(read(RESULTS / table)) == table_sha, "Changed table during processing")
    return dict(format=FORMAT, series=series, table=table.as_posix(), table_sha256=table_sha,
                profiles=len(groups), traces=total, steps=total*LENGTH,
                outputs={name: sha(read(folder/name)) for name in groups})


def build(series, destination=HOME, source=WORK):
    table, table_sha, groups = inputs(series)
    root = destination / series
    require(not root.exists() and not root.is_symlink(), "Do not replace an existing archive")
    traces = source / CACHES[series] / "traces"
    destination.mkdir(parents=True, exist_ok=True)
    require(not destination.is_symlink() and traces.is_dir(), "Bad input or destination")
    # Keep incomplete builds outside the published result tree.
    with TemporaryDirectory(dir=destination.parent.parent) as temp:
        pack = Path(temp) / series
        pack.mkdir()
        for name, rows in groups.items():
            write_pack(pack/name, rows, traces)
            print(series, name, len(rows), "rescored and round-tripped", flush=True)
        proof = receipt(series, table, table_sha, groups, pack)
        (pack / "index.json").write_bytes(encode(proof))
        pack.rename(root)
    return proof


def audit(series, directory=HOME, rescore=False, restore=None):
    table, table_sha, groups = inputs(series)
    folder = directory / series
    require(not directory.is_symlink() and not folder.is_symlink() and folder.is_dir(), "Invalid archive directory")
    require({p.name for p in folder.iterdir()} == set(groups) | {"index.json"}, "Missing or unexpected archive files")
    proof = receipt(series, table, table_sha, groups, folder)
    require(read(folder / "index.json") == encode(proof), "Incomplete or different archive receipt")
    if restore is not None:
        restore.mkdir(exist_ok=False)
    for name, rows in groups.items():
        raw = read(folder/name)
        require(sha(raw) == proof["outputs"][name], "Changed archive during audit")
        for record, payload in extract(raw, rows):
            if rescore:
                verify(record, payload)
            if restore is not None:
                target = restore / (member_name(record)+".gz")
                with target.open("xb") as stream:
                    stream.write(gzip.compress(payload, compresslevel=1, mtime=0))
                require(gzip.decompress(read(target)) == payload, "Incomplete recovered case")
    require(proof == receipt(series, table, table_sha, groups, folder), "Changed sources during audit")
    return proof


def recover(series, path, *, rescore=False):
    """Install into a fresh output directory only. Never write into a historical program cache."""
    require(not path.exists() and not path.is_symlink(), "Choose a new export directory")
    target = path.resolve()
    for protected in (RESULTS, *(WORK/c for c in CACHES.values())):
        require(not target.is_relative_to(protected.resolve()), "Do not export over a study archive or measurement folder")
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as temp:
        out = Path(temp)/"traces"
        proof = audit(series, rescore=rescore, restore=out)
        out.rename(target)
    return proof


def all_series(directory=HOME):
    require(set(SERIES) == set(CACHES), "Source mapping changed")
    require({p.name for p in directory.iterdir() if p.name != "README.md"} == set(SERIES),
            "Require all twelve series and no unknown entries")
    return list(SERIES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("pack", "check", "restore"))
    parser.add_argument("series", choices=[*SERIES, "all"])
    parser.add_argument("--rescore", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    require((args.action == "restore") == (args.output is not None), "Use --output only and always with restore")
    require(args.action == "check" or args.series != "all", "Publish or restore a single named series")
    series = all_series() if args.series == "all" else [args.series]
    profiles = traces = steps = 0
    for name in series:
        if args.action == "pack":
            build(name)
        if args.action == "restore":
            result = recover(name, args.output, rescore=args.rescore)
        else:
            result = audit(name, rescore=args.rescore)
        profiles += result["profiles"]
        traces += result["traces"]
        steps += result["steps"]
        print(name, result["traces"], result["steps"], "verified", flush=True)
    if args.series == "all":
        require((profiles, traces, steps) == (86, 1856, 4276224), "Unexpected reference scope")
        print(len(series), profiles, traces, steps, "complete")


if __name__ == "__main__":
    main()
