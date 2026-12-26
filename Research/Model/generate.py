"""Generate virtual adults and independent dopri5 vectors from a verified simglucose wheel.

No patient files are read. Only the ten adult *simulator* parameter sets are used.
Run from the repo root. Requires Python, NumPy, pandas and SciPy for reference vectors.
"""
from pathlib import Path
from types import ModuleType
from zipfile import ZipFile
import argparse
import csv
import hashlib
import io
import sys
import tempfile

WHEEL = "simglucose-0.2.11-py3-none-any.whl"
SHA = "e1313326a2ac595b17a3f3f898af999c951336eba7f0104551e8e4acad1376f7"
PARAMS = "BW Ib kabs kmax kmin b d Vg Vi Vmx Km0 k2 k1 p2u m1 m2 m4 m30 ki kp2 kp3 f ke1 ke2 Fsnc Vm0 kd ksc ka1 ka2 u2ss kp1".split()
HEADER = """// Generated with Research/Model/generate.py from simglucose 0.2.11.
// Copyright (c) 2017 Jinyu Xie, MIT. See Research/Model/LICENSE-simglucose.txt.
import Foundation

"""


def table(archive, name):
    text = archive.read(f"simglucose/params/{name}.csv").decode("utf8")
    return {row["Name"]: row for row in csv.DictReader(io.StringIO(text)) if row["Name"].startswith("adult#")}


def groups(values, width, indent):
    return (",\n" + indent).join(", ".join(values[i:i+width]) for i in range(0, len(values), width))


def cohort(archive):
    adults = table(archive, "vpatient_params")
    quest = table(archive, "Quest")
    assert set(quest) == set(adults) and len(quest) == 10
    body = HEADER + "extension TrioAdapt.VirtualAdult {\n    static let all: [Self] = [\n"
    for name in sorted(adults):
        p = adults[name]
        q = quest[name]
        state = [p[f"x0_{i:2}"] for i in range(1, 14)] + ["0", "0", "0"]
        params = [f"{key.lower()}: {p[key]}" for key in PARAMS]
        body += f"""        Self(
            number: {int(name[-3:])}, carbRatio: {q['CR']}, questCF: {q['CF']}, daily: {q['TDI']},
            initial: SIMD16(
                {groups(state, 4, '                ')}
            ),
            {groups(params, 3, '            ')}
        ),
"""
    return body + "    ]\n}\n"


def golden(archive, directory):
    # Load the upstream T1DPatient verbatim. Its unrelated gym registration is
    # not imported. Provide only the file locator used by pkg_resources.
    for file in ("patient/t1dpatient.py", "patient/base.py", "params/vpatient_params.csv"):
        archive.extract(f"simglucose/{file}", directory)
    locator = ModuleType("pkg_resources")
    locator.resource_filename = lambda package, path: str(Path(directory, package, path))
    sys.modules["pkg_resources"] = locator
    sys.path.insert(0, directory)
    from simglucose.patient.t1dpatient import T1DPatient, Action

    from scipy.integrate import solve_ivp
    from types import SimpleNamespace

    standard = []
    precise = []
    for index in range(1, 11):
        model = T1DPatient.withName(f"adult#{index:03}")
        params = SimpleNamespace(**model._params.to_dict())
        basal = params.u2ss * params.BW / 6000
        standard.append([])
        precise.append([])
        state = model.state.copy()
        remaining = 0
        stomach = 0.0
        eaten = 0
        portion = 0
        for minute in range(360):
            meal = {30: 51, 125: 19, 300: 7}.get(minute, 0)
            insulin = basal * (0 if 187 <= minute < 224 else 1) + (0.65 if 25 <= minute < 30 else 0)
            model.step(Action(CHO=meal, insulin=insulin))
            # Restart a high-accuracy solve at every discontinuity. Same upstream
            # differential equations, independent numerical and meal handling.
            remaining += meal
            if remaining and not portion:
                stomach = state[0] + state[1]
                eaten = 0
            portion = min(5, remaining)
            remaining -= portion
            eaten += portion
            action = Action(CHO=portion, insulin=insulin)
            sol = solve_ivp(T1DPatient.model, (minute, minute+1), state,
                            args=(action, params, stomach, eaten), method="DOP853", rtol=1e-11, atol=1e-12)
            if not sol.success:
                raise RuntimeError(sol.message)
            state = sol.y[:, -1]
            if minute + 1 in (1, 30, 45, 70, 125, 165, 220, 290, 360):
                standard[-1].extend([model.state[3] / params.Vg, model.observation.Gsub])
                precise[-1].extend([state[3] / params.Vg, state[12] / params.Vg])

    body = HEADER + "enum MetabolicReference {\n"
    for label, series in [("standard", standard), ("precise", precise)]:
        body += f"    static let {label}: [[Double]] = [\n"
        for values in series:
            body += "        [\n            " + groups([f"{v:.10f}" for v in values], 4, "            ") + "\n        ],\n"
        body += "    ]\n"
    return body + "}\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    parser.add_argument("--check", action="store_true", help="compare generated Swift without writing")
    args = parser.parse_args()
    if hashlib.sha256(args.wheel.read_bytes()).hexdigest() != SHA:
        raise ValueError(f"Expected verified {WHEEL}")
    Path("Research/.build").mkdir(exist_ok=True)
    with ZipFile(args.wheel) as archive, tempfile.TemporaryDirectory(dir="Research/.build") as directory:
        outputs = {
            "Trio/Sources/APS/TrioAdapt/Generated/VirtualAdults.swift": cohort(archive),
            "TrioTests/TrioAdaptTests/Generated/MetabolicReference.swift": golden(archive, directory),
        }
        for path, data in outputs.items():
            if args.check:
                if Path(path).read_text() != data:
                    raise RuntimeError(f"Mismatch in {path}")
            else:
                Path(path).write_text(data)
            print(f"{path}  sha256={hashlib.sha256(data.encode()).hexdigest()}")


if __name__ == "__main__":
    main()
