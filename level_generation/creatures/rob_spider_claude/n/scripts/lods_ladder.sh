#!/usr/bin/env bash
# Far LODs of export/<model>.glb by the LOD playbook ladder (lod_repair_claude/scripts/repair.py, as the devil's
# lods_ladder_dv.sh): LOD2/LOD3 rebuilt with their own unwrap and maps transferred from LOD0 (colour, mask; variants
# kept), the first step passing the outline/colour gate; LOD0/LOD1 and clips unchanged -> shadow feet back on their
# LOD0 vertices -> winding -> reduction UV audit. Writes export/<model>.glb in place (input kept as
# export/<model>_ladder_src.glb). Usage: lods_ladder.sh <model>   Env: LADDER=<repair.py --ladder spec>
set -euo pipefail
M=$1
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
repo=/home/pjasicek/github/OpenYAMM
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; lr="$repo/level_generation/creatures/lod_repair_claude"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
cp "$here/export/$M.glb" "$here/export/${M}_ladder_src.glb"
run="${M}_$(date +%Y%m%d_%H%M%S)"
ladder=(); [[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
slot=("$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16)
if [[ ${F4_WIDOW_SLOT:-0} == 1 ]]; then slot=(); fi
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  "${slot[@]}" python3 "$lr/scripts/repair.py" \
  --source "$here/export/${M}_ladder_src.glb" "${ladder[@]}" "$M" 2>&1 | grep -E "RESULT|rror" || true)
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/$M/result.json")
echo "LADDER $run $step"
Q python3 "$here/scripts/shadow_feet.py" "$lr/work/$run/$M/$step.glb" "$here/export/$M.glb" Spider | tail -1 | cut -c1-200
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$here/export/$M.glb" | tail -1
Q "$G" "$repo/level_generation/creatures/claude_shared/reduction_uv_audit.py" "$here/export/$M.glb" \
  "$here/export/${M}_runtime_lod0.glb" | grep -E "LOD[0-3]" | cut -c1-160
