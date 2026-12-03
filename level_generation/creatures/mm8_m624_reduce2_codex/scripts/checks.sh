#!/usr/bin/env bash
# Run from the repository root within a single 8 GB heavyslot.
set -euo pipefail
p=level_generation/creatures/mm8_m624_reduce2_codex
src=$p/work/before_rework/mm8_m624.glb
g=$p/review/gates
shared=level_generation/creatures/claude_shared
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export CREATURE_3D_TOKEN
CREATURE_3D_TOKEN=$(python3 -c 'import json; print(json.load(open("output/creature_3d_locks/mm8_m624.json"))["token"])')
blender_check() {
    local script=$1 label=$2 out wrapper_log status=0
    shift 2
    out=$g/${script}_${label}.log
    wrapper_log=$(tools/run_creature_blender.sh "$p/scripts/$script.py" "$@") || status=$?
    cp "${wrapper_log#Blender log: }" "$out"
    return "$status"
}
python3 "$p/scripts/contract.py"
for model in "$src" "$p/work/r80.glb" "$p/work/r20.glb"; do
    label=$(basename "$model" .glb)
    python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$model" > "$g/winding_$label.log"
    python3 "$shared/motion_audit.py" "$model" --out "$g/motion"
done
for label in r80 r20; do
    python3 "$shared/reduction_uv_audit.py" "$p/work/$label.glb" "$src" --json "$g/uv_$label.json" > "$g/uv_$label.log"
    python3 level_generation/creatures/mm8_m624_reduce_claude/scripts/grip_check.py "$src" "$p/work/$label.glb" > "$g/grip_$label.log"
done
python3 "$shared/texture_quality.py" "$src" "$p/work/r80.glb" "$p/work/r20.glb" --json "$g/texture.json" > "$g/texture.log"
python3 "$shared/floor/floor_audit.py" --world mm8 --match 'Naga ?' --json "$g/floor.json" > "$g/floor.log"
for label in before r20; do
    model=$src
    if [[ $label == r20 ]]; then model=$p/work/r20.glb; fi
    python3 level_generation/creatures/audit_mm678_20261111/lod_audit/shadow_check.py 88.57583468 "$model" > "$g/shadow_$label.json"
    blender_check lod_check "$label" "$model" "$label"
done
blender_check posed all
python3 "$p/scripts/silhouette.py"
python3 tools/run_creature_review.py --project "$p" check > "$g/viewer.log"
