#!/usr/bin/env bash
# Runtime GLB (after mm6_gua_rebuild_claude/scripts/build_runtime.sh): textured export -> MM9 EBORA clips -> death legs -> wing keys -> hand rests -> arm separations (arm_separate_ap.txt) -> jitter gate ->
# prepare -> LOD1 by a collapse that keeps the atlas's chart borders (lod1_seam_loop.sh, after rob_winged_priest_claude:
# no LOD1 face off its chart) -> shadow fix -> tier variants -> far LODs by the LOD playbook ladder
# (lod_repair_claude/scripts/repair.py: curvature-weighted collapse, own far maps) -> floor -> tiny shadow parts -> winding.
# Never installs (pilot).
# Usage: TOKEN=<lease> scripts/build_runtime.sh <master blend> <tag>
# Env: LADDER=<repair.py --ladder spec> (default c0.2499/0.0999,c0.2499/0.1249: the gate's LOD2 0.25 and LOD3 0.10 first)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; S="$repo/level_generation/creatures/claude_shared"
blend="$1"; tag="$2"; W="$here/work"; X="$here/export"; mkdir -p "$X"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
"$here/scripts/B.sh" export_ap.py "$blend" "$W/ap_tex_$tag.glb" "$here/scripts/tex_ap.json" | tail -1
Q "$G" "$here/scripts/clips_mm9.py" "$W/ap_tex_$tag.glb" "$W/ap_clips_$tag.glb" "$here/scripts/roles_ap.json" "$W/clips_$tag.json" | tail -1 | cut -c1-200
Q "$G" "$here/scripts/death_legs.py" "$W/ap_clips_$tag.glb" "$W/ap_legs_$tag.glb" | tail -1
Q "$G" "$here/scripts/wing_keys.py" "$W/ap_legs_$tag.glb" "$W/ap_wings_$tag.glb" "$W/wings_$tag.json" | tail -2 | cut -c1-300
cur="$W/ap_wings_$tag.glb"; k=0
while IFS= read -r line; do
  [[ -z "$line" || "$line" == \#* ]] && continue
  k=$((k + 1)); nxt="$W/ap_rest${k}_$tag.glb"
  eval "$G $here/scripts/hand_rest.py $cur $nxt $line" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" | tail -1 | cut -c1-200
  cur="$nxt"
done < "$here/scripts/hand_rest_ap.txt"
while IFS= read -r line; do
  [[ -z "$line" || "$line" == \#* ]] && continue
  k=$((k + 1)); nxt="$W/ap_rest${k}_$tag.glb"
  eval "$G $here/scripts/arm_separate.py $cur $nxt $line" 2>&1 | grep ARMSEP
  cur="$nxt"
done < "$here/scripts/arm_separate_ap.txt"
"$G" "$here/scripts/jitter_compare.py" "$W/ap_wings_$tag.glb" "$cur" Fidget,AttackRanged,AttackMelee,Death,Dead \
  "Bip01 L Hand,Bip01 R Hand,Bip01 L Forearm,Bip01 R Forearm" 2>&1 | grep -E "SPIKE|JITTER (PASS|FAIL)"
Q "$G" "$repo/tools/prepare_actor_glb.py" "$cur" "$X/rob_archpriest_lod0.glb" | tail -1
bash "$here/scripts/lod1_seam_loop.sh" "$X/rob_archpriest_lod0.glb" "$X/rob_archpriest_lods.glb" | grep -E "ROUND"
Q "$G" "$here/scripts/shrink_shadow_lods.py" "$X/rob_archpriest_lods.glb" "$X/rob_archpriest_lods_shadowfix.glb" Archpriest | tail -1
Q "$G" "$S/region_variants.py" "$X/rob_archpriest_lods_shadowfix.glb" "$W/tiers_$tag.glb" "$here/textures/ap_ramps.json" \
  --extra Archpriest openyamm_specular=0 --extra Archpriest pbr.metallicFactor=0 | tail -1
run="rob_archpriest_${tag}_$(date +%Y%m%d_%H%M%S)"; lr="$repo/level_generation/creatures/lod_repair_claude"
(cd "$lr" && LOD_REPAIR_RUN="$run" LOD_REPAIR_PYTHON="$lr/venv/bin/python" LOD_RENDER_CULL=1 \
  python3 "$lr/scripts/repair.py" --source "$W/tiers_$tag.glb" --ladder "${LADDER:-c0.2499/0.0999,c0.2499/0.1249}" \
  rob_archpriest 2>&1 | grep -E "RESULT|rob_archpriest c|rob_archpriest r")
step=$(python3 "$here/scripts/ladder_step.py" "$lr/work/$run/rob_archpriest/result.json")
echo "LADDER $run $step"
cp "$lr/work/$run/rob_archpriest/$step.glb" "$W/ladder_$tag.glb"
Q "$G" "$S/floor/floor_fix.py" "$W/ladder_$tag.glb" "$X/rob_archpriest.glb" $(cat "$here/scripts/floor_ops.txt") --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" "$here/scripts/shadow_tiny_parts.py" "$X/rob_archpriest.glb" "$X/rob_archpriest.glb" | tail -1
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$X/rob_archpriest.glb" | tail -1
ls -la "$X/rob_archpriest.glb"
