#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
export TMPDIR="$p/work" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [[ ${1:-} != checks ]]; then bash "$p/scripts/build_runtime.sh" "${1:-}"; fi
"$p/../../../tools/heavy.sh" 4 python3 -B "$p/scripts/gate4.py"
"$p/../../../tools/heavy.sh" 4 python3 -B "$p/scripts/grade_check.py"
bash "$p/scripts/rebuild.sh" reimport
bash "$p/scripts/gait.sh" "$p/export/mm6_nobl_astra.glb" "$p/review/s4/gait.txt"
"$p/../../../tools/heavy.sh" 4 python3 -B "$p/scripts/switches.py"
bash "$p/scripts/review_viewer.sh"
