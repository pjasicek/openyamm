#!/usr/bin/env bash
# Runtime GLBs of the tiers B and C model (Harbinger, Ritualist; 0 credits), the tier A chain (build_runtime.sh) on the
# body with hair (work/body_bc_v2.glb: restore_hair.py, swap_left_hand.py) and the banner-crescent back part:
# splice (tiers b, c as KHR_materials_variants) -> prepare_actor_glb -> fan_clear against the banner crescent
# (work/bc/contour.json, crescent_info.json from bc_back_build.py) -> LOD1 (lod1_seam_loop.sh) -> shadow LOD1 tuck ->
# far LODs by the lod_repair ladder -> shadow feet -> tier mappings on every LOD (fix_variant_mappings.py) ->
# banner_add.py (banner bones, cloth simulation on every clip, banner primitives on every LOD and shadow mesh) ->
# export/rob_winged_priest_bc.glb; attachment export/rob_winged_priest_bc_crescent.glb (bc_back_build.py); winding on
# both.
# Env: FROM=ladder (reuse export/rob_winged_priest_bc_ladder_src.glb), FROM=banners (reuse
# export/rob_winged_priest_bc_body.glb), LADDER=<repair.py --ladder spec>.
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_winged_priest_claude
repo=/home/pjasicek/github/OpenYAMM
if [[ ${1:-} != --in-slot ]]; then
  exec "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
E="$here/export"
from="${FROM:-all}"
if [[ "$from" == "all" ]]; then
  Q "$G" "$here/scripts/bc_back_build.py" "$here/work/bc/prop" "${BODY_BC:-$here/work/body_bc_v2.glb}" "$E/rob_winged_priest_bc_crescent.glb" \
    "$here/work/bc" | grep -E "LAYOUT|ATTACHMENT|BANNER"
  Q "$G" "$here/scripts/splice_body.py" "$here/work/base/mm6_cle.glb" "${BODY_BC:-$here/work/body_bc_v2.glb}" "$E/rob_winged_priest_bc_lod0.glb" \
    b="${MAPS_BC:-$here/textures}/rob_b" c="${MAPS_BC:-$here/textures}/rob_c"
  Q python3 "$repo/tools/prepare_actor_glb.py" "$E/rob_winged_priest_bc_lod0.glb" "$E/rob_winged_priest_bc_runtime_lod0.glb" | tail -1
  Q "$G" "$here/scripts/fan_clear.py" "$E/rob_winged_priest_bc_runtime_lod0.glb" "$E/rob_winged_priest_bc_fanclear_lod0.glb" \
    "$here/work/bc/contour.json" "$here/work/bc/crescent_info.json" --margin 0.008 --sigma 1.5 --tol 0.0005 | cut -c1-300
  bash "$here/scripts/lod1_seam_loop.sh" --in-slot "$E/rob_winged_priest_bc_fanclear_lod0.glb" "$E/rob_winged_priest_bc_lods.glb" \
    | grep -E "ROUND|LOD triangles"
  Q "$G" "$here/scripts/shrink_shadow_lods.py" "$E/rob_winged_priest_bc_lods.glb" "$E/rob_winged_priest_bc_ladder_src.glb" \
    | tail -1 | cut -c1-200
fi
if [[ "$from" == "all" || "$from" == "ladder" ]]; then
  run="rob_winged_priest_bc_$(date +%Y%m%d_%H%M%S)"
  lr="$repo/level_generation/creatures/lod_repair_claude"
  ladder=()
  [[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
  (cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
    python3 "$lr/scripts/repair.py" \
    --source "$E/rob_winged_priest_bc_ladder_src.glb" "${ladder[@]}" rob_winged_priest_bc 2>&1 | grep RESULT)
  step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/rob_winged_priest_bc/result.json")
  echo "LADDER $run $step"
  Q python3 "$here/scripts/shadow_feet.py" "$lr/work/$run/rob_winged_priest_bc/$step.glb" "$E/rob_winged_priest_bc_body.glb"
fi
python3 "$here/scripts/fix_variant_mappings.py" "$E/rob_winged_priest_bc_body.glb" "$E/rob_winged_priest_bc_body_mapped.glb"
Q "$G" "$here/scripts/banner_add.py" "$E/rob_winged_priest_bc_body_mapped.glb" "$E/rob_winged_priest_bc.glb" "$here/work/bc/layout.json" \
  "$here/work/bc/prop" "$E/rob_winged_priest_bc_crescent.glb" "$here/work/bc/banner_sim.json"
for f in rob_winged_priest_bc rob_winged_priest_bc_crescent; do
  Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$E/$f.glb" | grep WINDING
done
rm -f "$E/rob_winged_priest_bc_lods.geometry.glb"
ls -la "$E/rob_winged_priest_bc.glb" "$E/rob_winged_priest_bc_crescent.glb"
