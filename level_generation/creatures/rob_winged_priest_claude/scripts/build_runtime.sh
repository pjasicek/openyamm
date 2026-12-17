#!/usr/bin/env bash
# Runtime GLBs of rob_winged_priest from the locked work files (0 credits):
# bald body (work/body_bald_v4.glb, export_body.py on work/uv_v4.blend: remove_hair_shell.py, reshape_skull.py, swap_left_hand.py)
# (env BODY overrides it; audit lane F3 2026-12-12 builds work/body_bald_v5.glb from cuff_fix_wp.py's uv_v5.blend)
# spliced into a copy of the base Cleric GLB (clips kept byte for byte) with the per-tier maps -> prepare_actor_glb
# (normal convention) -> fan_clear (arms and head kept out of the crescents) -> LOD1 by a collapse that keeps the
# atlas's chart borders (lod1_seam_loop.sh: no LOD1 face off its chart) -> shadow LOD1 tucked -> far LODs by the LOD
# playbook ladder (own far maps, tucked shadows) -> shadow feet raised back above the floor (shadow_feet.py) ->
# winding; the crescents attachment in Socket_Back's space (wings_model_v2.glb from export_wings.py on work/wings_v2.blend: chamfered rim).
# Usage: scripts/build_runtime.sh <tier>=<maps prefix> [...]   (e.g. a=textures/rob_a)
# Env: FROM=ladder starts at the far ladder (reuses export/rob_winged_priest_ladder_src.glb); LADDER=<repair.py
# --ladder spec> (default: the playbook's fallback ladder).
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
repo="$(cd -- "$here/../../.." && pwd)"
if [[ ${1:-} != --in-slot ]]; then
  exec "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
cd "$here"
if [[ "${FROM:-all}" != "ladder" ]]; then
  Q "$G" scripts/splice_body.py work/base/mm6_cle.glb ${BODY:-work/body_bald_v4.glb} export/rob_winged_priest_lod0.glb "$@"
  Q python3 "$repo/tools/prepare_actor_glb.py" export/rob_winged_priest_lod0.glb export/rob_winged_priest_runtime_lod0.glb
  Q "$G" scripts/fan_clear.py export/rob_winged_priest_runtime_lod0.glb export/rob_winged_priest_fanclear_lod0.glb \
    work/wings/contour.json work/wings_v1_info.json --margin 0.008 --sigma 1.5 --tol 0.0005 | grep -E "Death|Running" \
    | cut -c1-300
  bash scripts/lod1_seam_loop.sh --in-slot export/rob_winged_priest_fanclear_lod0.glb export/rob_winged_priest_lods.glb \
    | grep -E "ROUND|LOD triangles"
  Q "$G" scripts/shrink_shadow_lods.py export/rob_winged_priest_lods.glb export/rob_winged_priest_ladder_src.glb \
    | tail -1 | cut -c1-200
fi
# far LODs: the LOD playbook ladder (lod_repair_claude/scripts/repair.py): first passing step, own far maps, tucked
# shadows; LOD0/LOD1 and the clips stay as built above
run="rob_winged_priest_$(date +%Y%m%d_%H%M%S)"
lr="$repo/level_generation/creatures/lod_repair_claude"
ladder=()
[[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  python3 "$lr/scripts/repair.py" \
  --source "$here/export/rob_winged_priest_ladder_src.glb" "${ladder[@]}" rob_winged_priest 2>&1 | grep RESULT)
step=$(python3 scripts/ladder_step.py "$lr/work/$run/rob_winged_priest/result.json")
echo "LADDER $run $step"
Q python3 scripts/shadow_feet.py "$lr/work/$run/rob_winged_priest/$step.glb" export/rob_winged_priest.glb
Q "$G" scripts/wings_attachment.py work/wings_model_v2.glb export/rob_winged_priest.glb export/rob_winged_priest_crescents.glb
for f in rob_winged_priest rob_winged_priest_crescents; do
  Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/$f.glb | grep WINDING
done
rm -f "$here/export/rob_winged_priest_lods.geometry.glb"
ls -la export/rob_winged_priest.glb export/rob_winged_priest_crescents.glb
