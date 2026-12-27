#!/usr/bin/env bash
# Full cross-language check using only the captured development histories in the repository.
set -euo pipefail
cd "$(dirname "$0")/../.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
source_dir=Trio/Sources/APS/TrioAdapt
work=$(mktemp -d)
trap 'rm -f -- "$work/rows.csv" "$work/parity"; rmdir -- "$work"' EXIT
python3 Research/Study/notice_fit.py --parity "$work/rows.csv"
swiftc -parse-as-library -O "$source_dir/Control/NoticeInput.swift" "$source_dir/Generated/NoticeRanks.swift" \
    Research/Support/NoticeRankParity.swift -o "$work/parity"
"$work/parity" < "$work/rows.csv"
