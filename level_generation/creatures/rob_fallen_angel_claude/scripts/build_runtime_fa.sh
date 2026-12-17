#!/usr/bin/env bash
# Runtime GLB of rob_fallen_angel from the locked work files (0 credits):
# robe weights copied from the legs (reweight_robe.py on work/body_<rev>.glb) -> splice into a copy of the base Angel
# (clips byte for byte) -> legs together under the robe in Death and Dead (legs_together.py) -> prepare_actor_glb
# (normal convention) -> floor_fix (the flight loop lifted as one so the robe
# clears the floor; the corpse onto the floor) -> LOD1 by a collapse that keeps the atlas's chart borders
# (lod1_seam_loop.sh) -> shadow LOD1 tucked -> far LODs by the LOD playbook ladder -> shadow feet -> winding.
# Usage: scripts/build_runtime_fa.sh <rev>     Env: FROM=ladder (reuse export/rob_fallen_angel_ladder_src.glb), LADDER,
# MAPS=<maps prefix> (default textures/rob_fa; the forearm fix: work/forearm/rob_fa_v16)
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
rev=$1
e=$here/export/rob_fallen_angel
if [[ "${FROM:-all}" != "ladder" ]]; then
  Q "$G" "$here/scripts/reweight_robe.py" "$here/work/body_$rev.glb" "$here/work/parts_$rev.npz" \
    "$here/work/body_${rev}_rw.glb" | tail -1 | cut -c1-200
  Q "$G" "$here/scripts/splice_fa.py" "$here/work/base/mm7_m150.glb" "$here/work/body_${rev}_rw.glb" \
    "${e}_lod0.glb" a="${MAPS:-$here/textures/rob_fa}" | tail -1 | cut -c1-200
  Q "$G" "$here/scripts/legs_together.py" "${e}_lod0.glb" "$here/work/legs_lod0.glb" 0.5 | tail -1
  Q python3 "$repo/tools/prepare_actor_glb.py" "$here/work/legs_lod0.glb" "${e}_runtime_lod0.glb"
  Q python3 "$repo/level_generation/creatures/claude_shared/floor/floor_fix.py" "${e}_runtime_lod0.glb" \
    "${e}_floor_lod0.glb" --raise-uniform Walking --ground-death Death Dead | tail -4
  bash "$here/scripts/lod1_seam_loop.sh" "${e}_floor_lod0.glb" "${e}_lods.glb" | grep -E "ROUND|LOD triangles|REMAIN"
  Q "$G" "$here/scripts/shrink_shadow_lods.py" "${e}_lods.glb" "${e}_ladder_src.glb" M150 | tail -1 | cut -c1-200
fi
run="rob_fallen_angel_$(date +%Y%m%d_%H%M%S)"
lr="$repo/level_generation/creatures/lod_repair_claude"
ladder=()
[[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 python3 "$lr/scripts/repair.py" \
  --source "${e}_ladder_src.glb" "${ladder[@]}" rob_fallen_angel 2>&1 | grep RESULT)
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/rob_fallen_angel/result.json")
echo "LADDER $run $step"
Q python3 "$here/scripts/shadow_feet.py" "$lr/work/$run/rob_fallen_angel/$step.glb" "$e.glb" M150
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$e.glb" | grep WINDING
ls -la "$e.glb"
