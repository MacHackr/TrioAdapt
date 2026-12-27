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
python3 Research/Support/check_identity.py
python3 Research/Support/check_xcode_project.py --workspace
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
    xcrun lipo "$app/Trio" -verify_arch arm64
    python3 Research/Support/check_identity.py --product "$app"
    echo "Unsigned iOS device build succeeded."
    exit 0
fi
destination=${DESTINATION:-"platform=iOS Simulator,name=iPhone 17,OS=27.0"}
xcodebuild build-for-testing "${common[@]}" -scheme "$scheme" -destination "$destination" \
    "${flags[@]}" 'CODE_SIGN_IDENTITY=-' 2>&1 | tee "$work/build.log"
python3 Research/Support/check_identity.py --product "$work/DerivedData/Build/Products/Debug-iphonesimulator/Trio.app"
# Swift Testing suites are named after the type, also when the display name is localized.
python3 Research/Support/apple_results.py --selectors > "$work/selectors.txt"
suites=()
while IFS= read -r selector; do
    suites+=("$selector")
done < "$work/selectors.txt"
[[ ${#suites[@]} -gt 0 ]] || exit 1
xcodebuild test-without-building "${common[@]}" -scheme "$scheme" -destination "$destination" \
    -parallel-testing-enabled NO -resultBundlePath "$work/results.xcresult" "${suites[@]}" \
    2>&1 | tee "$work/test.log"
xcrun xcresulttool get test-results summary --path "$work/results.xcresult" > "$work/summary.json"
xcrun xcresulttool get test-results tests --path "$work/results.xcresult" > "$work/tests.json"
python3 Research/Support/apple_results.py "$work"
