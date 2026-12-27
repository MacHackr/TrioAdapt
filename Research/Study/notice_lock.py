"""Record the successful full Python/Swift arithmetic check before any scheduling comparison."""
import argparse
import json
from pathlib import Path
import subprocess

from campaign import ROOT
from fork_runner import publish
from notice import digest
from notice_capture import OUT, SWIFT

SCRIPT = ROOT / "Research/Support/notice_parity.sh"
HERE = Path(__file__).parent
EXPECTED = "Verified 25200 synthetic days, 1108800 features, 50400 integer ranks and 25200 invitations."


def receipt():
    ranking = json.loads((OUT/"ranking.json").read_bytes())
    inputs = [SCRIPT, SCRIPT.with_name("NoticeRankParity.swift"), SWIFT/"Generated/NoticeRanks.swift",
              SWIFT/"Control/NoticeInput.swift", *(HERE/name for name in (
                  "notice.py", "notice_model.py", "notice_capture.py", "notice_fit.py", "notice_lock.py")),
              OUT/"capture.json", OUT/"groups.csv", OUT/"daily.jsonl.gz"]
    if ranking["examples"] != 25200 or ranking["source_sha256"] != digest(inputs[2].read_bytes()):
        raise ValueError("Incomplete fitted rankings or Swift transfer")
    return dict(model=digest((OUT/"ranking.json").read_bytes()), examples=25200, features=1108800, rankings=50400,
                invitations=25200, inputs={path.name: digest(path.read_bytes()) for path in inputs})


def confirm(write=False):
    before = receipt()
    process = subprocess.run([SCRIPT], cwd=ROOT, text=True, stdout=subprocess.PIPE, check=True)
    if process.stdout.splitlines()[-1:] != [EXPECTED] or receipt() != before:
        raise ValueError("Failed rank verification or changed inputs")
    data = (json.dumps(before, sort_keys=True, indent=2)+"\n").encode()
    if write:
        publish(OUT, "parity.json", data)
    if (OUT/"parity.json").read_bytes() != data:
        raise ValueError("Archived verification no longer matches")
    print(process.stdout, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    confirm(parser.parse_args().write)
