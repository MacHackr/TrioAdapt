"""Independent app event-stream reproductions. Produce in an empty directory, audit in another process."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import gzip
from hashlib import sha256
import io
import json
import math
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory, NamedTemporaryFile

from build_phone_module import ROOT, DEFAULT, SHARED, REFERENCE, digest, encode, load, require

HERE = Path(__file__).parent.resolve() / "ReplayHarness"
SOURCE = HERE / "Reference.swift.in"
RECORDS = HERE / "records"
RESOURCES = ROOT / "Trio/Resources"
FIELDS = {"cgm", "preFactor", "factors", "edits", "rescueCount"}


@dataclass(frozen=True)
class Case:
    family: str
    subject: int
    seed: int
    trigger: str
    policy: str

    @property
    def series(self):
        return f"{self.family}-{self.subject}-{self.seed}"

    @property
    def key(self):
        return f"{self.trigger}-{self.policy}"

    def arguments(self):
        return [str(self.subject), str(self.seed), self.trigger, self.policy, self.series]


CASES = {
    "primary": Case("TA01", 9, 4104, "pulseDown", "fixed"),
    "validation": Case("TA04", 202, 9101, "down", "standard"),
    "coordination": Case("TA07", 308, 9201, "down", "standard"),
    "offset": Case("TA11", 401, 9302, "up", "fixed"),
    "transfer": Case("TA03", 101, 8101, "up", "standard"),
    "cadence": Case("TA05", 201, 9101, "pulseUp", "spaced"),
    "stress": Case("TA01", 3, 5101, "gap", "fixed"),
}


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    require(not path.is_symlink(), "Unexpected symlink")
    if path.exists():
        require(path.read_bytes() == data, f"Refuse to replace {path}")
        return
    with NamedTemporaryFile(dir=path.parent) as temp:
        temp.write(data)
        temp.flush()
        os.link(temp.name, path)


def zip_data(raw):
    stream = io.BytesIO()
    with gzip.GzipFile(fileobj=stream, mode="wb", filename="", mtime=0) as writer:
        writer.write(raw)
    return stream.getvalue()


def link(folder):
    build, flags, objects = load(folder)
    target = folder / "program"
    require(not target.exists(), "A linked program already exists")
    with TemporaryDirectory(dir=folder) as temp:
        runner = Path(temp) / "program"
        runner.mkdir()
        source = runner / "ReplayProof.swift"
        source.write_bytes(SOURCE.read_bytes())
        binary = runner / "replay"
        sp.run([*flags, source, *objects, "-o", binary], cwd=ROOT, check=True)
        proof = dict(module=build, source=digest(source), program=digest(binary))
        save(runner / "identity.json", encode(proof))
        runner.rename(target)
    return identify(folder)[0]


def validate_build(proof):
    module = proof["module"]
    require(module["reference"] == REFERENCE and module["shared"] == SHARED, "Wrong source revision")
    require(module["originalSources"] == 73 and module["sharedFiles"] == 188, "Unrecognized closure")
    require("-O" in module["flags"] and all("PACKAGE" not in x for x in module["flags"]), "Incorrect flags")
    require(all(len(s) == 64 and len(bytes.fromhex(s)) == 32
                for s in [proof["program"], *module["files"].values()]), "Invalid file digests")
    require(proof["source"] == digest(SOURCE), "Changed runner")


def identify(folder):
    binary = folder / "program/replay"
    proof = json.loads((binary.parent / "identity.json").read_bytes())
    validate_build(proof)
    require(proof["program"] == digest(binary), "Changed local executable")
    require(proof["module"] == load(folder)[0], "Changed local module")
    return proof, binary


def strict_object(pairs):
    require(len(pairs) == len(dict(pairs)), "Repeated property")
    return dict(pairs)


def parse(data):
    return json.loads(data, object_pairs_hook=strict_object)


def integer(x):
    return type(x) is int


def validate(item, case):
    require(set(item) == FIELDS | {"series", "key", "changes", "steps"}, "Unexpected projection fields")
    require(item["series"] == case.series and item["key"] == case.key, "Different trial")
    require(item["steps"] == list(range(12, 2305, 12)) and all(map(integer, item["steps"])), "Progress mismatch")
    require(len(item["cgm"]) == len(item["factors"]) == 1728, "Shortened projection")
    require(all(x is None or integer(x) for x in item["cgm"]), "Invalid reading")
    require((None in item["cgm"]) == (case.trigger == "gap"), "Unexpected gap state")
    require(all(type(x) in (float, int) and math.isfinite(x) and x > 0
                for x in [*item["factors"], item["preFactor"]]), "Invalid factor")
    require(integer(item["rescueCount"]) and 0 <= item["rescueCount"] <= 288, "Invalid rescue count")
    edits = item["edits"]
    require(edits == sorted(set(edits)) and len(edits) <= 3
            and all(integer(x) and 0 <= x < 1728 for x in edits), "Invalid edit list")
    prior = (-1, -1)
    for step, zone in item["changes"]:
        require(integer(step) and integer(zone) and prior[0] < step < 1728
                and 0 <= zone <= 3 and zone != prior[1], "Invalid zone change")
        prior = (step, zone)
    require(prior[0] >= 0 and item["changes"][0][0] == 0, "Missing first model state")


def check_signal(item, case, signal):
    require(signal["subject"] == case.subject and signal["seed"] == case.seed, "Wrong signal identity")
    selected = signal["cases"][case.key]
    for key in FIELDS:
        require(item[key] == selected[key], f"{case.series}/{case.key}: mismatch in {key}")
    return selected["sha256"]


def check_plasma(item, case, signal, model):
    trace = check_signal(item, case, signal)
    require(model["format"] == 1 and model["pack"] == case.series
            and model["revision"] == signal["revision"] and model["cases"].keys() == signal["cases"].keys(),
            "Model unbound")
    for key, entry in model["cases"].items():
        require(entry["sha256"] == signal["cases"][key]["sha256"], "Wrong source trace")
    require(model["cases"][case.key]["changes"] == item["changes"], "Model zone mismatch")
    return trace


def paths(case):
    return RESOURCES / "TrioAdapt" / (case.series+".json"), RESOURCES / "TrioAdaptPlasma" / (case.series+"-zones.json")


def produce(folder, plans):
    proof, program = identify(folder)
    work = folder / "fresh"
    save(work / "identity.json", encode(proof))
    for plan in plans:
        case = CASES[plan]
        path = work / (plan+".json.gz")
        if not path.exists():
            # The run receives only the frozen case selectors. Do not supply any archived data.
            with TemporaryDirectory() as temp:
                result = sp.run([program, "produce", *case.arguments()], cwd=temp, capture_output=True,
                                env={**os.environ, "TZ": "Europe/Berlin"}, check=True, timeout=14400)
            require(digest(program) == proof["program"], "Program changed while running")
            save(path, zip_data(result.stdout))
        item = parse(gzip.decompress(path.read_bytes()))
        validate(item, case)
        signal, _ = paths(case)
        check_signal(item, case, parse(signal.read_bytes()))
        print(plan, case.series, case.key, "sensor matched", digest(path), flush=True)


def audit_line(case, item, raw, program=None):
    validate(item, case)
    signal, model = paths(case)
    before = [digest(signal), digest(model)]
    trace = check_plasma(item, case, parse(signal.read_bytes()), parse(model.read_bytes()))
    if program is not None:
        with TemporaryDirectory() as temp:
            path = Path(temp) / "readout.json"
            path.write_bytes(raw)
            output = sp.check_output([program, "audit", *case.arguments(), path, signal, model],
                                     cwd=temp, text=True, timeout=300)
            require(output.strip() == f"Matched {case.series} {case.key} 1728 192", "App audit incomplete")
    require(before == [digest(signal), digest(model)], "Assets changed during check")
    return dict(pack=case.series, case=case.key, local=sha256(raw).hexdigest(),
                signal=before[0], plasma=before[1], trace=trace, steps=2304, hours=192, displayed=1728,
                missing=item["cgm"].count(None), edits=len(item["edits"]), rescues=item["rescueCount"])


def audit(folder, records, *, offline, publish=False):
    require(not (offline and publish), "Only an actual Swift audit may generate the receipt")
    source = records if offline else folder / "fresh"
    proof = parse((source / "identity.json").read_bytes())
    validate_build(proof)
    program = None
    if not offline:
        linked, program = identify(folder)
        require(proof == linked, "Different program identity")
    contents = {"identity.json": encode(proof)}
    rows = {}
    for plan, case in CASES.items():
        name = plan+".json.gz"
        contents[name] = (source / name).read_bytes()
        raw = gzip.decompress(contents[name])
        rows[plan] = audit_line(case, parse(raw), raw, program)
        print(plan, case.series, case.key, "matched including model")
    if program is not None:
        require(digest(program) == proof["program"], "Program changed during audit")
    contents["verified.json"] = encode(dict(algorithm=SHARED, reference=REFERENCE, program=proof["program"],
                                             cases=rows, totalSteps=2304*len(rows), displaySteps=1728*len(rows)))
    if publish:
        for name, data in contents.items():
            save(records / name, data)
    if offline or publish:
        require({p.name for p in records.iterdir()} == set(contents), "Unexpected record set")
        for name, data in contents.items():
            require((records / name).read_bytes() == data, "Unexpected bytes in "+name)
    print("Verified", len(rows), "local projections.", "Python only." if offline else "Python and Swift.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("link", "produce", "audit", "check"))
    parser.add_argument("--work", type=Path, default=DEFAULT)
    parser.add_argument("--plans", nargs="+", choices=CASES)
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--records", type=Path, default=RECORDS)
    args = parser.parse_args()
    require(not args.publish or args.action == "audit", "--publish requires an audit")
    require(not args.plans or args.action == "produce", "--plans is only for local production")
    workspace = args.work.resolve()
    if args.action == "link":
        print(link(workspace)["program"])
    elif args.action == "produce":
        produce(workspace, args.plans or CASES)
    else:
        audit(workspace, args.records, offline=args.action == "check", publish=args.publish)


if __name__ == "__main__":
    main()
