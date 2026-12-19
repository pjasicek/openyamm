#!/usr/bin/env bash
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
heavy="$p/../../../tools/heavy.sh"
preview="$p/export/mm7_m426_astra.glb"
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
r="$p/review/s4"
for task in gate4 means4; do
    "$heavy" 4 python3 "$s/$task.py"
done
"$heavy" 4 python3 "$s/sheets4.py" switches
for prop in "$preview" "$p/export/mm7_m426_wand_astra.glb"; do
    "$heavy" 6 "$p/../claude_shared/gltf_venv/bin/python" -W ignore "$p/../../decorations/mm8_3d/animated/scripts/check_winding.py" "$prop"
done | tee "$r/winding.txt"
