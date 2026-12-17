#!/usr/bin/env bash
# Runtime GLB of one Water spirit tier (rob_water_spirit_<tier>: the tiers differ in geometry, so one file each) from
# the locked work files (0 credits): splice into a copy of the base gorgon mm7_m282 (clips byte for byte, its own
# paint) -> ws_clips.py (the water-burst cast in Attack, the bow hand relaxed) -> prepare_actor_glb (normal convention)
# -> LOD1 by a collapse that keeps the atlas's chart borders (lod1_seam_loop.sh) -> shadow LOD1 tucked -> far LODs by
# the LOD playbook ladder -> shadow feet -> winding.
# Usage: scripts/build_runtime_ws.sh <rev> <tier>     Env: LADDER (e.g. c0.2499/0.1249), MAPS_SUFFIX (maps
# textures/rob_ws_<tier><suffix>_*, e.g. _f4), CREATURE_TOKEN (the lease for lod1_seam_loop.sh)
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
if [[ ${1:-} != --in-slot ]]; then
  exec "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
rev=$1; t=$2
stem=rob_water_spirit_$t
e=$here/export/$stem
mkdir -p "$here/export"
Q "$G" "$here/scripts/splice_ws.py" "$here/work/base/mm7_m282.glb" "$here/work/skinned_${rev}_$t.glb" \
  "$here/work/splice_$t.glb" "$t=$here/textures/rob_ws_${t}${MAPS_SUFFIX:-}" | tail -1 | cut -c1-200
Q "$G" "$here/scripts/ws_clips.py" "$here/work/splice_$t.glb" "${e}_lod0.glb" | tail -2 | cut -c1-200
Q python3 "$repo/tools/prepare_actor_glb.py" "${e}_lod0.glb" "${e}_runtime_lod0.glb"
bash "$here/scripts/lod1_seam_loop.sh" --in-slot "${e}_runtime_lod0.glb" "${e}_lods.glb" | grep -E "ROUND|LOD triangles|REMAIN"
Q "$G" "$here/scripts/shrink_shadow_lods.py" "${e}_lods.glb" "${e}_ladder_src.glb" M282 | tail -1 | cut -c1-200
run="${stem}_$(date +%Y%m%d_%H%M%S)"
lr="$repo/level_generation/creatures/lod_repair_claude"
ladder=()
[[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  python3 "$lr/scripts/repair.py" \
  --source "${e}_ladder_src.glb" "${ladder[@]}" "$stem" 2>&1 | grep RESULT)
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/$stem/result.json")
echo "LADDER $run $step"
Q python3 "$here/scripts/shadow_feet.py" "$lr/work/$run/$stem/$step.glb" "$e.glb" M282
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$e.glb" | grep WINDING
ls -la "$e.glb"
