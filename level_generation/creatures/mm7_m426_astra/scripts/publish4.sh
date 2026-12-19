#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
preview="$p/export/mm7_m426_astra.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
r="$p/review/s4"
for task in viewer4 check_review; do
    "$heavy" 4 python3 "$s/$task.py"
done
