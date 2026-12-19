#!/usr/bin/env bash
# All authoring inputs are local. Use the approved Stage 4 buffers for both exports.
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
heavy="$p/../../../tools/heavy.sh"
far="$p/../lod_repair_claude"
work="$p/work/s4b"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PATH="$p/scripts/bin:$PATH" LOD_RENDER_CULL=1
if [[ ${1:-} != checks ]]; then
    "$heavy" 4 python3 -B "$p/scripts/morning.py"
    "$heavy" 4 python3 -B "$p/scripts/maps4b.py" prepare
    "$heavy" 16 timeout 900 "$far/venv/bin/python" "$far/scripts/transfer_textures.py" \
        "$work/morning.built.glb" Swordsman "$work/bake_morning"
    "$heavy" 16 timeout 900 "$far/venv/bin/python" "$p/scripts/maps4b.py" publish
fi
"$heavy" 4 python3 -B "$p/scripts/grade_check.py" --4b
"$heavy" 4 python3 -B "$p/scripts/colour_review.py" --export
"$heavy" 4 python3 -B "$p/scripts/switches.py"
"$heavy" 16 timeout 900 "$far/venv/bin/python" "$p/scripts/publish_review.py" --maps-only
"$heavy" 16 timeout 500 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
    --python "$p/../claude_shared/look_check.py" -- "$p/export/mm6_nobl_astra.glb" "$p/review/look.png" \
    --neck "Bip01 Neck" --head "Bip01 Head" --size 344 --cols 3 \
    --turns '0,0;60,0;-60,0;0,-35;60,-35;-60,-35;0,35;60,35;-60,35'
bash "$p/scripts/review_viewer.sh"
