#!/usr/bin/env bash
# Runtime GLB of the Archdevil Executioner (V of rob_archdevil; install is not part of this script), the Archdevil's a2
# chain without the tabard: textured export (uv_ex2.blend: inflated build, Meshy hand leftovers removed) -> MM9
# STAGE1DEMON clips -> upright posture layer -> half-joint helpers -> floor pass -> Death head clearance -> hands out of
# the body over Death + Dead (arm_clear_ad.py: tabard-free body, the other hand counted, every Dead frame) -> hand
# weight clusters -> prepare -> LODs -> LOD1 by chart-safe reduction (lod1_seamlock.py, WK 0) -> shadow fix -> tier
# ramps (ex_ramps.json: ex_a, ex_b, ex_c) -> floor -> winding -> burning-eye emission (head set; Maestro xm1024 eye
# median sRGB 245,139,21 = linear 1.0,0.28,0.01) -> bone audit -> far
# LOD ladder. The scythe (socket, fist, swing) is scripts/scythe_ex.sh on the result.
# Usage: scripts/build_runtime_ex.sh [blend, default work/uv_ex2.blend]
#   Env: SKIP_EXPORT=1, LADDER_SKIP=1, FROM_SEAMLOCK=1 (reuse export/<n>_lods.glb)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; n=rob_executioner; N=Executioner
BL="${1:-$here/work/uv_ex2.blend}"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
cd "$here"
if [[ "${FROM_SEAMLOCK:-0}" != 1 ]]; then
[[ "${SKIP_EXPORT:-0}" == 1 ]] || "$here/scripts/B.sh" export_ex.py "$BL" "$here/work/ex_body_tex.glb"
Q "$G" scripts/clips_mm9.py work/ex_body_tex.glb work/ex_c0.glb scripts/roles_dv.json work/clips.json | tail -1 | cut -c1-260
Q "$G" scripts/posture_dv.py work/ex_c0.glb work/ex_c0p.glb | tail -1 | cut -c1-120
Q "$G" scripts/half_keys.py work/ex_c0p.glb work/ex_c1.glb | tail -1
Q "$G" ../claude_shared/floor/floor_fix.py work/ex_c1.glb work/ex_c2f.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/head_bump.py work/ex_c2f.glb work/ex_c2b.glb Death 0.4 0.62 0.95 1.25 25 | grep 0.79 || true
Q "$G" scripts/arm_clear_ad.py work/ex_c2b.glb work/ex_final_clips.glb LR work/arm_clear.json | grep -E "CLEAR|DEPTH|Traceback|Error" | cut -c1-260 || true
Q "$G" scripts/hand_weights.py work/ex_final_clips.glb work/ex_final_hw.glb | tail -1
Q "$G" "$repo/tools/prepare_actor_glb.py" work/ex_final_hw.glb export/${n}_runtime_lod0.glb | tail -1 | cut -c1-160
SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 "$here/scripts/B.sh" build_actor_lods.py "$here/export/${n}_runtime_lod0.glb" "$here/export/${n}_lods.glb" --mesh-node $N --max-influences 4
fi
Q "$G" scripts/lod1_seamlock.py export/${n}_lods.glb export/${n}_lods_sl.glb | grep SEAMLOCK | cut -c1-200
Q "$G" scripts/shrink_shadow_lods.py export/${n}_lods_sl.glb export/${n}_lods_shadowfix.glb $N | tail -1 | cut -c1-160
Q "$G" ../claude_shared/region_variants.py export/${n}_lods_shadowfix.glb work/ex_tiers.glb textures/ex_ramps.json \
  --extra Executioner openyamm_specular=0 --extra Executioner pbr.metallicFactor=0 | tail -1 | cut -c1-160
Q "$G" ../claude_shared/floor/floor_fix.py work/ex_tiers.glb work/ex_floor.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/fix_winding.py work/ex_floor.glb work/ex_wound.glb | tail -1 | cut -c1-120
Q "$G" ../claude_shared/emission.py work/ex_wound.glb export/${n}.glb --material ExecutionerHead_ --mask textures/ex_head_emission_mask.png \
  --color ex_a=1.0,0.28,0.01 --color ex_b=1.0,0.28,0.01 --color ex_c=1.0,0.28,0.01 --strength ${EMIT:-0.9} --gamma 1.6 --pulse 0.25,1.4 | tail -1 | cut -c1-160
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/${n}.glb | tail -1
python3 ../claude_shared/bone_length_audit.py export/${n}.glb | tail -2 | cut -c1-160
ls -la export/${n}.glb
[[ "${LADDER_SKIP:-0}" == 1 ]] || bash "$here/scripts/lods_ladder_ex.sh"
