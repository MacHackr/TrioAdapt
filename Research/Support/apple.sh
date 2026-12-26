#!/usr/bin/env bash
# Build the original workspace. Never archive, install on hardware, upload or request provisioning.
set -euo pipefail
cd "$(dirname "$0")/../.."
target=${1:-simulator}
case "$target" in
    simulator|device) ;;
    *) echo "Use simulator or device." >&2; exit 2 ;;
esac
if [[ $(uname -s) != Darwin ]] || ! command -v xcodebuild >/dev/null; then
    echo "An Apple host with Xcode is required for this check." >&2
    exit 2
fi
export CI=true TZ=Europe/Berlin
xcodebuild -version
python3 Research/Support/check_isolation.py
if git submodule status --recursive | grep -Eq '^[-+U]'; then
    echo "Submodules missing, mismatched or conflicted." >&2
    exit 1
fi
work=$(mktemp -d "${TMPDIR:-/tmp}/TrioAdapt-${target}.XXXXXX")
echo "Build evidence in $work"
# Keep the entire build out of the source tree. No team ID or profile is needed.
common=(-workspace Trio.xcworkspace -derivedDataPath "$work/DerivedData"
        -onlyUsePackageVersionsFromResolvedFile)
flags=(-disableAutomaticPackageResolution -skipPackagePluginValidation -skipMacroValidation
       -quiet COMPILER_INDEX_STORE_ENABLE=NO DEVELOPMENT_TEAM= CODE_SIGN_STYLE=Manual
       PROVISIONING_PROFILE_SPECIFIER= BUNDLE_IDENTIFIER=org.nightscout.offline.trioadapt.bench
       TRIO_APP_GROUP_ID=group.org.nightscout.offline.trioadapt.bench)
if [[ "$target" == device ]]; then
    scheme=Trio
else
    scheme="Trio Tests"
fi
xcodebuild -resolvePackageDependencies "${common[@]}" -scheme "$scheme" 2>&1 | tee "$work/resolve.log"
if [[ "$target" == device ]]; then
    xcodebuild build "${common[@]}" -scheme "$scheme" -configuration Debug \
        -destination 'generic/platform=iOS' "${flags[@]}" CODE_SIGNING_ALLOWED=NO \
        2>&1 | tee "$work/device.log"
    app="$work/DerivedData/Build/Products/Debug-iphoneos/Trio.app"
    test -f "$app/Trio"
    test -f "$app/TA01-3-4101.json"
    xcrun lipo -verify_arch arm64 "$app/Trio"
    test "$(plutil -extract CFBundleDisplayName raw "$app/Info.plist")" = TrioAdapt
    test "$(plutil -extract CFBundleIdentifier raw "$app/Info.plist")" = org.nightscout.offline.trioadapt.bench
    test "$(plutil -extract AppGroupID raw "$app/Info.plist")" = group.org.nightscout.offline.trioadapt.bench
    echo "Unsigned iOS device build succeeded."
    exit 0
fi
destination=${DESTINATION:-"platform=iOS Simulator,name=iPhone 17,OS=27.0"}
xcodebuild build-for-testing "${common[@]}" -scheme "$scheme" -destination "$destination" \
    "${flags[@]}" 'CODE_SIGN_IDENTITY=-' 2>&1 | tee "$work/build.log"
# Swift Testing suites are named after the type, also when the display name is localized.
suites=()
for file in TrioTests/TrioAdapt{,App}Tests/*Tests.swift; do
    suites+=("-only-testing:TrioTests/$(basename "$file" .swift)")
done
xcodebuild test-without-building "${common[@]}" -scheme "$scheme" -destination "$destination" \
    -parallel-testing-enabled NO -resultBundlePath "$work/results.xcresult" "${suites[@]}" \
    2>&1 | tee "$work/test.log"
xcrun xcresulttool get test-results summary --path "$work/results.xcresult" > "$work/summary.json"
python3 - "$work/summary.json" <<'PY'
import json
import sys
with open(sys.argv[1]) as f:
    summary = json.load(f)
print(summary)
if summary.get("passedTests", 0) < 30 or summary.get("failedTests", 1) != 0:
    raise SystemExit("Failed or incomplete iOS test selection")
PY
