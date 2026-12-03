#!/usr/bin/env bash
# Run from the repository root under the shared heavy slot.
set -euo pipefail
p=level_generation/creatures/mm7_m266_reduce2_codex
src=$p/work/before_rework/mm7_m266.glb
g=$p/review/gates
shared=level_generation/creatures/claude_shared
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 REA_NODE=M266
export CREATURE_3D_TOKEN
CREATURE_3D_TOKEN=$(python3 -c 'import json; print(json.load(open("output/creature_3d_locks/mm7_m266.json"))["token"])')
blender_check() {
    local script=$1 label=$2 out wrapper_log status=0
    shift 2
    out=$g/${script}_${label}.log
    wrapper_log=$(tools/run_creature_blender.sh "$p/scripts/$script.py" "$@") || status=$?
    cp "${wrapper_log#Blender log: }" "$out"
    return "$status"
}
for label in before r20; do
    model=$src
    if [[ $label == r20 ]]; then model=$p/work/r20.glb; fi
    python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$model" > "$g/winding_$label.log"
    python3 "$shared/motion_audit.py" "$model" --out "$g/motion"
    blender_check check_heads_glb "$label" "$model"
    blender_check glb_stretch "$label" "$model" M266
    blender_check lod_check "$label" "$model" "$label"
done
python3 "$shared/texture_quality.py" "$src" "$p/work/r20.glb" --json "$g/texture.json" > "$g/texture.log"
python3 "$shared/reduction_uv_audit.py" "$p/work/r20.glb" "$src" --json "$g/uv.json" > "$g/uv.log"
python3 "$shared/floor/floor_audit.py" --world mm7 --match 'Hydra ?' --json "$g/floor.json" > "$g/floor.log"
