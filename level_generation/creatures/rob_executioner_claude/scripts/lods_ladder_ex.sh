#!/usr/bin/env bash
# Far LODs of export/rob_executioner.glb by the LOD playbook ladder (lod_repair_claude/scripts/repair.py, as L5 on the
# Apostle): LOD2/LOD3 rebuilt with their own unwrap and maps transferred from LOD0 (colour, mask, emission; variants
# kept), first step passing the outline/colour gate; LOD0/LOD1 and clips unchanged -> shadow feet back on their LOD0
# vertices -> winding -> reduction UV audit. Writes export/rob_executioner.glb in place (the input kept as
# export/rob_executioner_ladder_src.glb). Usage: scripts/lods_ladder_ad.sh   Env: LADDER=<repair.py --ladder spec>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; lr="$repo/level_generation/creatures/lod_repair_claude"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
cp "$here/export/rob_executioner.glb" "$here/export/rob_executioner_ladder_src.glb"
run="rob_executioner_$(date +%Y%m%d_%H%M%S)"
ladder=(); [[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 python3 "$lr/scripts/repair.py" \
  --source "$here/export/rob_executioner_ladder_src.glb" "${ladder[@]}" rob_executioner 2>&1 | grep -E "RESULT|rror" || true)
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/rob_executioner/result.json")
echo "LADDER $run $step"
cd "$here"
Q python3 scripts/shadow_feet.py "$lr/work/$run/rob_executioner/$step.glb" export/rob_executioner.glb Executioner | tail -1 | cut -c1-200
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/rob_executioner.glb | tail -1
Q "$G" ../claude_shared/reduction_uv_audit.py export/rob_executioner.glb export/rob_executioner_runtime_lod0.glb | grep -E "LOD[0-3]" | cut -c1-160
ls -la export/rob_executioner.glb
