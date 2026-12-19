#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$p/../../../tools/heavy.sh"
models="$p/../../../assets_source/worlds"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
"$heavy" 4 python3 -B "$p/review/inputs/motion_strength.py" "$models/mm6/models/mm6_nobl.glb" \
    "$models"/mm9/models/mm9_{nobleman,highwayman,clansoldier,lichking,lizardorc}.glb "$p/work/candidate.glb" > "$p/review/strength.txt"
bash "$p/scripts/rebuild.sh" rig
"$heavy" 16 timeout 500 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
    --python "$p/../claude_shared/look_check.py" -- "$p/work/candidate.glb" "$p/review/look.png" \
    --neck "Bip01 Neck" --head "Bip01 Head" --size 344 --cols 3 \
    --turns '0,0;60,0;-60,0;0,-35;60,-35;-60,-35;0,35;60,35;-60,35'
