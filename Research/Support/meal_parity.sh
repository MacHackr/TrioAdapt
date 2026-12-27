#!/usr/bin/env bash
# Run from the repository root with Swift and the packages pinned in FORK_SELECTION.md.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
folder=Research/Results/TA07/Training
source_dir=Trio/Sources/APS/TrioAdapt
work=$(mktemp -d)
trap 'rm -f -- "$work/rows.csv" "$work/parity"; rmdir -- "$work"' EXIT
python3 Research/Study/meal_forest.py --parity "$work/rows.csv"
swiftc -parse-as-library -O "$source_dir/Control/MealForest.swift" "$source_dir/Generated/MealTrees.swift" \
    Research/Support/MealForestParity.swift -o "$work/parity"
count=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["decisions"])' "$folder/manifest.json")
"$work/parity" "$count" < "$work/rows.csv"
