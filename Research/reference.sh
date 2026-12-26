#!/usr/bin/env bash
# Test the immutable upstream archive, keeping parity diagnostic files out of the checkout.
set -euo pipefail
cd "$(dirname "$0")/.."
base=3491b2b12894cabc5701f9b036be00e25c685485
git cat-file -e "$base^{commit}"
git diff --exit-code "$base" -- Trio/Sources/APS/OpenAPSSwift TrioTests/OpenAPSSwiftTests \
    Trio/Sources/APS/Extensions/DecimalExtensions.swift Trio/Sources/Models/Preferences.swift
mkdir -p Research/.build
snapshot=$(mktemp -d "$PWD/Research/.build/reference.XXXXXXXX")
echo "Reference $base in $snapshot"
git archive "$base" AlgorithmPackage Trio/Sources TrioTests/OpenAPSSwiftTests GlucoseSmoothing | tar -xf - -C "$snapshot"
swift --version
export TZ=Europe/Berlin
export TRIO_PACKAGE="$snapshot/AlgorithmPackage"
python3 Research/Support/verify_sources.py "$TRIO_PACKAGE"
status=0
Research/swift.sh test > "$snapshot/oref.log" 2>&1 || status=$?
tail -n 2 "$snapshot/oref.log"
if [[ $status != 0 ]]; then
    # Preserve the non-zero upstream result. A separate diagnostic identifies the exact
    # pre-existing Linux differences, and fails on any new difference.
    python3 Research/Support/check_parity.py "$snapshot" || exit "$status"
fi
swift test -j "${SWIFT_JOBS:-4}" --package-path "$snapshot/GlucoseSmoothing" > "$snapshot/smoothing.log" 2>&1 || {
    tail -n 20 "$snapshot/smoothing.log"
    exit 1
}
tail -n 1 "$snapshot/smoothing.log"
if [[ $status != 0 ]]; then
    echo "Upstream parity test FAILED (status $status). Only the four documented Linux discrepancies were present."
    exit "$status"
fi
