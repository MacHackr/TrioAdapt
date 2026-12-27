"""Build the portable code used by the app from an immutable checkout, without either package flag."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory

from check_shared_target import ROOT, compile_module
from verify_sources import verify

REFERENCE = "3491b2b12894cabc5701f9b036be00e25c685485"
SHARED = "350f580a22412e235d803f17d90c2e5af0a737bc"
DEFAULT = ROOT / "Research/.build/phone-replay"
FILES = ("AlgorithmPackage", "Trio/Sources", "TrioTests", "GlucoseSmoothing")


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(info):
    return (json.dumps(info, indent=2, sort_keys=True) + "\n").encode()


def compiler():
    return sp.check_output(["swiftc", "--version"], text=True).strip().splitlines()


def checkout(revision, folder):
    files = list(FILES)
    if revision == SHARED:
        files += ["Research/Support/CoreGraphics.swift", "Research/Support/LinuxLocalization.swift"]
    folder.mkdir()
    with sp.Popen(["git", "archive", revision, *files], cwd=ROOT, stdout=sp.PIPE) as archive:
        sp.run(["tar", "-xf", "-", "-C", folder], stdin=archive.stdout, check=True)
        require(archive.wait() == 0, "Incomplete Git archive")


def build(folder):
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "module"
    require(not target.exists(), "Use a fresh directory for a new build")
    with TemporaryDirectory(dir=folder) as temp:
        current, base, out = (Path(temp) / p for p in ("current", "baseline", "module"))
        checkout(SHARED, current)
        checkout(REFERENCE, base)
        verify(base / "AlgorithmPackage", current / "AlgorithmPackage")
        out.mkdir()
        args, objects, count = compile_module(out, emit_objects=True, optimized=True, root=current)
        require(count == 188, "Unexpected shared source list")
        public = [str(x) if x != out else "@module" for x in args]
        key = dict(reference=REFERENCE, shared=SHARED, originalSources=73, sharedFiles=count,
                   flags=public, objects=[path.name for path in objects], compiler=compiler(),
                   files={p.name: digest(p) for p in out.iterdir() if p.is_file()})
        (out / "module.json").write_bytes(encode(key))
        out.rename(target)
    return load(folder)[0]


def load(folder):
    out = folder / "module"
    key = json.loads((out / "module.json").read_bytes())
    require(key["shared"] == SHARED and key["reference"] == REFERENCE and key["compiler"] == compiler(),
            "Module does not match the pinned build")
    require(key["sharedFiles"] == 188 and key["originalSources"] == 73, "Unexpected input counts")
    actual = {p.name: digest(p) for p in out.iterdir() if p.is_file() and p.name != "module.json"}
    require(actual == key["files"] and "Trio.swiftmodule" in actual, "Local module changed")
    flags = key["flags"]
    require(flags[:8] == ["swiftc", "-swift-version", "5", "-I", "@module", "-parse-as-library",
                          "-whole-module-optimization", "-O"], "Expected an optimized independent Swift module")
    require(flags[8:] in (["-Xfrontend", "-import-module", "-Xfrontend", "LinuxLocalization"],
                          ["-target", "arm64-apple-macosx14.0"], ["-target", "x86_64-apple-macosx14.0"]),
            "Unexpected platform flags")
    require(key["objects"] in (["CoreGraphics.o", "LinuxLocalization.o", "Trio.o"], ["Trio.o"])
            and set(key["objects"]) <= actual.keys(), "Bad object list")
    return key, [out if x == "@module" else x for x in flags], [out / x for x in key["objects"]]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, default=DEFAULT)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    location = options.work.resolve()
    proof = load(location)[0] if options.check else build(location)
    print("Verified", proof["shared"], proof["sharedFiles"], "inputs plus logger shim.", proof["files"]["Trio.o"])
