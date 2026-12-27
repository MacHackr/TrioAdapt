"""Black-box negative tests. None of these commands should return a trial, even a partial one."""
from argparse import ArgumentParser
import os
from pathlib import Path
import subprocess


INVALID = (
    "",
    "regime-reference",
    "regime-reference 1 4101 up fixed nominal",
    "regime-reference 201 4101 up fixed nominal",
    "regime-reference 401 9301 up fixed nominal",
    "regime-reference 3 4101 up fixed extra",
    "regime-reference 3 4101 up fixed nominal 1",
    "offset-evaluate 401 9301 up",
    "offset-evaluate 401 9301 up fixed 1",
    "offset-evaluate 400 9301 up fixed",
    "offset-evaluate 404 9303 up fixed",
    "offset-evaluate 404 9301 up spaced",
    "offset-evaluate 404 9301 reverse standard",
    "prefix trio 401 9300",
    "prefix trio 404 9303",
    "prefix sigmoid 401 9301",
    "trio 401 9300 up fixed 1",
    "trio 404 9303 up fixed 1",
    "trio 401 9301 up spaced 1",
    "trio 401 9301 up fixed 1 quest",
    "adapt 401 9301 up fixed 1",
    "schedule-search",
    "schedule-search 401 9301 up unknown direct",
    "schedule-search 401 9301 up trio direct",
    "schedule-search 401 9300 up regime direct",
    "schedule-search 401 9301 reverse regime classes",
    "schedule-search 301 9301 up regimeMemory classes",
    "schedule-search 401 9301 up regime unknown",
    "schedule-search 401 9301 up regime",
    "schedule-search 401 9301 up regime direct extra",
)


def verify(program):
    for arguments in INVALID:
        result = subprocess.run([program, *arguments.split()], capture_output=True, timeout=30,
                                env={**os.environ, "TZ": "Europe/Berlin"})
        if result.returncode != 1 or result.stdout or not result.stderr.startswith(b"trio-study: "):
            raise ValueError(f"{arguments!r} did not fail cleanly or produced output")
    print(f"{len(INVALID)} malformed or unregistered commands rejected without trial output.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    verify(parser.parse_args().binary.resolve(strict=True))
