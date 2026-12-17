#!/usr/bin/env bash
# Runtime GLB of rob_manticore from the locked work files (0 credits):
# splice (base clips byte for byte, six wing joints with procedural keys per clip from wing_motion.py, body and wings
# primitives with their own maps; body tiers as own paints, wing tiers as region mask and ramps) -> prepare_actor_glb
# (normal convention) -> wing gate -> LOD1 by a collapse that keeps the atlases' chart borders (lod1_seam_loop.sh) ->
# shadow LODs tucked -> far LODs by the LOD playbook ladder -> tier mappings on every LOD -> shadow feet -> winding.
# Usage: scripts/build_runtime_ma.sh <rev>     Env: FROM=ladder (reuse export/rob_manticore_ladder_src.glb), LADDER
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
rev=$1
e=$here/export/rob_manticore
t=$here/textures
mkdir -p "$here/export"
if [[ "${FROM:-all}" != "ladder" ]]; then
  Q "$G" "$here/scripts/splice_ma.py" "$here/work/base/mm7_m278.glb" "$here/work/skinned_$rev.glb" "${e}_lod0.glb" \
    "$t/rob_ma_wings" a="$t/rob_ma_body_a" b="$t/rob_ma_body_b" c="$t/rob_ma_body_c" \
    wingramps="$t/rob_ma_wings_ramps.json" | grep -E "PRIM|SPLICED|WINDING FIX" | cut -c1-200
  Q python3 "$repo/tools/prepare_actor_glb.py" "${e}_lod0.glb" "${e}_runtime_lod0.glb"
  Q "$G" "$here/scripts/wing_gate.py" "${e}_runtime_lod0.glb" "$here/review/wing_strip_$rev.png" | tail -1
  bash "$here/scripts/lod1_seam_loop.sh" "${e}_runtime_lod0.glb" "${e}_lods.glb" | grep -E "ROUND|LOD triangles|REMAIN"
  Q "$G" "$here/scripts/shrink_shadow_lods.py" "${e}_lods.glb" "${e}_ladder_src.glb" M278 | tail -1 | cut -c1-300
fi
run="rob_manticore_$(date +%Y%m%d_%H%M%S)"
lr="$repo/level_generation/creatures/lod_repair_claude"
ladder=()
[[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 python3 "$lr/scripts/repair.py" \
  --source "${e}_ladder_src.glb" "${ladder[@]}" rob_manticore 2>&1 | grep RESULT)
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/rob_manticore/result.json")
echo "LADDER $run $step"
python3 "$here/scripts/fix_variant_mappings.py" "$lr/work/$run/rob_manticore/$step.glb" "$here/work/ladder_mapped.glb"
Q python3 "$here/scripts/shadow_feet.py" "$here/work/ladder_mapped.glb" "$e.glb" M278
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$e.glb" | grep WINDING
ls -la "$e.glb"
