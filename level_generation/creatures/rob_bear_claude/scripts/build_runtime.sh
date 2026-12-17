#!/usr/bin/env bash
# The bear's runtime GLB (candidate; install is not part of this script; after rob_spider_claude/n/scripts/build_runtime.sh
# without tiers): textured export with every clip -> prepare (normal-map convention) -> LOD1 collapse (seam vertices and
# escaping faces held back, lod1_loop.sh) -> shadow LOD tuck -> winding fix and check -> far LOD ladder (LOD2/LOD3 own unwrap, maps transferred from
# LOD0; lod_repair_claude/scripts/repair.py) -> shadow feet -> winding -> reduction UV audit -> bone audit.
# Usage: build_runtime.sh <uv blend> [anim blend]
set -euo pipefail
UVB=$1; ANIM=${2:-}
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude
repo=/home/pjasicek/github/OpenYAMM
CS=$repo/level_generation/creatures/claude_shared
G=$CS/gltf_venv/bin/python
lr=$repo/level_generation/creatures/lod_repair_claude
M=rob_bear
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
mkdir -p "$n/export"
bash "$n/scripts/B.sh" export_bear.py "$UVB" "$n/work/${M}_tex.glb" $ANIM | grep "EXPORTED" | cut -c1-200
Q "$G" "$repo/tools/prepare_actor_glb.py" "$n/work/${M}_tex.glb" "$n/work/${M}_prepared.glb" | tail -1 | cut -c1-160
python3 "$n/scripts/bear_wrist_f3c.py" "$n/work/${M}_prepared.glb" "$n/export/${M}_runtime_lod0.glb"
# LOD1 rebuilt until no face is off its LOD0 chart (lod1_loop.sh; the plain collapse left 4)
bash "$n/scripts/lod1_loop.sh" "$n/export/${M}_runtime_lod0.glb" "$n/export/${M}_lods.glb" | grep "ROUND"
Q "$G" "$n/scripts/shrink_shadow_lods.py" "$n/export/${M}_lods.glb" "$n/export/${M}_lods_shadowfix.glb" Bear | tail -1 | cut -c1-160
Q "$G" "$n/scripts/fix_winding.py" "$n/export/${M}_lods_shadowfix.glb" "$n/export/${M}_ladder_src.glb" | tail -1 | cut -c1-160
run="${M}_$(date +%Y%m%d_%H%M%S)"
ladder=(); [[ -n "${LADDER:-}" ]] && ladder=(--ladder "$LADDER")
slot=("$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16)
if [[ ${F3_BEAR_SLOT:-0} == 1 ]]; then slot=(); fi
LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  "${slot[@]}" python3 "$lr/scripts/repair.py" --source "$n/export/${M}_ladder_src.glb" "${ladder[@]}" "$M" \
  > "$n/work/ladder_$run.log" 2>&1
grep 'RESULT' "$n/work/ladder_$run.log"
step=$(python3 "$n/scripts/ladder_step.py" "$lr/work/$run/$M/result.json")
echo "LADDER $run $step"
Q python3 "$n/scripts/shadow_feet.py" "$lr/work/$run/$M/$step.glb" "$n/work/${M}_feet.glb" Bear | tail -1 | cut -c1-200
Q "$G" "$n/scripts/fix_winding.py" "$n/work/${M}_feet.glb" "$n/work/${M}_wound.glb" | tail -1 | cut -c1-160
# audit lane F2 (2026-12-12): Death/Dead corpse keys (scripts/corpse_fix.sh)
bash "$n/scripts/corpse_fix.sh" "$n/work/${M}_wound.glb" "$n/work/${M}_rest.glb"
python3 "$n/scripts/f3c_heel.py" "$n/work/${M}_rest.glb" "$n/export/$M.glb"
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$n/export/$M.glb" | tail -1
Q "$G" "$CS/reduction_uv_audit.py" "$n/export/$M.glb" "$n/export/${M}_runtime_lod0.glb" | grep -E "LOD[0-3]" | cut -c1-160
python3 "$CS/bone_length_audit.py" "$n/export/$M.glb" | tail -2 | cut -c1-160
ls -la "$n/export/$M.glb"
