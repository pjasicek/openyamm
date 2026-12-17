#!/usr/bin/env bash
# Eye LODs from export/rob_eye_runtime_lod0.glb (build_lod0_eye.sh): LOD1 by a collapse that keeps the atlas's chart
# borders (lod1_seam_loop.sh) -> shadow LODs tucked inside -> far LODs by the LOD playbook ladder -> tier mappings on
# every LOD -> winding. No feet: no shadow-feet step.
# Usage: bash scripts/build_runtime_eye.sh <rob_eye | rob_eye_a>   Env: FROM=ladder, LADDER
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude
repo=/home/pjasicek/github/OpenYAMM
if [[ ${1:-} != --in-slot ]]; then
  exec "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$0" --in-slot "$@"
fi
shift
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
stem=${1:-rob_eye}
e=$here/export/$stem
if [[ "${FROM:-all}" != "ladder" ]]; then
  bash "$here/scripts/lod1_seam_loop.sh" --in-slot "${e}_runtime_lod0.glb" "${e}_lods.glb" | grep -E "ROUND|LOD triangles|REMAIN"
  Q "$G" "$here/scripts/shrink_shadow_lods.py" "${e}_lods.glb" "${e}_ladder_src.glb" Eye | tail -1 | cut -c1-300
fi
run="${stem}_$(date +%Y%m%d_%H%M%S)"
lr="$repo/level_generation/creatures/lod_repair_claude"
ladder=()
[[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  python3 "$lr/scripts/repair.py" \
  --source "${e}_ladder_src.glb" "${ladder[@]}" "$stem" 2>&1 | grep RESULT)
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/$stem/result.json")
echo "LADDER $run $step"
python3 "$here/scripts/fix_variant_mappings.py" "$lr/work/$run/$stem/$step.glb" "$e.glb"
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$e.glb" | grep -E "WINDING|INVERTED"
ls -la "$e.glb"
