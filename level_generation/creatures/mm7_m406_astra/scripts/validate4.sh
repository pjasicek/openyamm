#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python3 "$r/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
    "$p/export/mm7_m406_astra.glb" | tee "$p/review/s4/winding.txt"
bash "$s/step.sh" reimport > "$p/work/reimport.log" 2>&1
for check in gait grip arm; do
    "$r/tools/heavy.sh" 5 bash "$s/gates.sh" "$check" stage4
done
bash "$s/review_viewer.sh"
