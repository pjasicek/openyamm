#!/usr/bin/env bash
# Requires the frozen 4b and 4c snapshots and the compiled 4c validators.
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$p/../../../tools/heavy.sh"
scripts="$p/../lod_repair_claude/scripts"
work="$p/work/faces4d"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$heavy" 4 python3 -B "$p/scripts/surface4d.py"
bash "$p/scripts/rebuild.sh" loops4d
"$heavy" 4 python3 -B "$p/scripts/paint4d.py"
"$heavy" 16 env LOD_RENDER_CULL=1 PATH="$p/scripts/bin:$PATH" timeout 360 bash "$scripts/audit.sh" \
    "$work/audit" "$work/mm6_nobl_astra.glb"
"$heavy" 4 python3 -B "$p/scripts/sheet4d.py" --outline
"$heavy" 4 python3 -B "$p/scripts/sheet4d.py"
"$heavy" 4 python3 -B "$p/scripts/gate4d.py" --publish
for glb in mm6_nobl_astra mm6_nobl_sword_astra; do
    "$heavy" 4 python3 -B "$p/../../decorations/mm8_3d/animated/scripts/check_winding.py" "$p/export/$glb.glb"
done
for level in 0 1 2; do
    bash "$p/scripts/rebuild.sh" reimport --4d "$level"
done
bash "$p/scripts/review_viewer.sh" --4d
"$heavy" 4 python3 -B "$p/scripts/receipt4d.py"
