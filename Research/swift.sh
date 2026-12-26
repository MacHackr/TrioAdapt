#!/usr/bin/env bash
# Standalone package builds. Does not modify the Xcode targets or oref sources.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
if ! command -v swift >/dev/null; then
    echo "Put a Swift 6.2 toolchain on PATH first." >&2
    exit 2
fi
export TRIO_RECORD_GOLDENS=0
export TZ=${TZ:-Europe/Berlin}
action=${1:?expected test, build or run}
shift
flags=()
if [[ $(uname -s) == Linux ]]; then
    shim="$here/.build/linux"
    mkdir -p "$shim"
    swiftc -emit-module -module-name CoreGraphics -emit-module-path "$shim/CoreGraphics.swiftmodule" \
        "$here/Support/CoreGraphics.swift"
    swiftc -emit-library -static -emit-module -module-name LinuxLocalization \
        -emit-module-path "$shim/LinuxLocalization.swiftmodule" -o "$shim/libLinuxLocalization.a" \
        "$here/Support/LinuxLocalization.swift"
    flags=(-Xswiftc "-I$shim" -Xswiftc -Xfrontend -Xswiftc -import-module \
           -Xswiftc -Xfrontend -Xswiftc LinuxLocalization -Xlinker "$shim/libLinuxLocalization.a")
fi
exec swift "$action" --package-path "${TRIO_PACKAGE:-$here/../AlgorithmPackage}" \
    -j "${SWIFT_JOBS:-4}" "${flags[@]}" "$@"
