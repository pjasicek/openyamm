#!/usr/bin/env bash
# Runtime GLB of the Archdevil (V of rob_devil; install is not part of this script), the devil's r6 chain without the
# whip and its fist (both hands empty, MM9's own hand motion): textured export (uv_ad.blend; a2: the Meshy hands'
# leftover claw pieces removed) -> MM9 STAGE1DEMON clips -> upright posture layer (the devil's knee and 20 deg toe-in)
# -> half-joint helpers -> floor pass -> tabard cloth keys (tabard_keys.py: front and back panels, leg collision,
# floor; a2: damped, low-passed, hinge bend capped) -> Death head clearance -> hands out of the body over Death + Dead
# (arm_clear_ad.py, a2) -> hand weight clusters -> prepare -> LODs -> LOD1 by chart-safe reduction (lod1_seamlock.py,
# a2) -> shadow fix -> tier ramps (ad_ramps.json, one tier) -> floor -> winding -> eye and brow-flame emission (head
# set) -> bone audit -> far LOD ladder -> corpse fix.
# Usage: scripts/build_runtime_ad.sh [blend, default work/uv_ad.blend]   Env: SKIP_EXPORT=1, LADDER_SKIP=1, FROM_SEAMLOCK=1 (reuse export/<n>_lods.glb)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; n=rob_archdevil; N=Archdevil
BL="${1:-$here/work/uv_ad.blend}"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
cd "$here"
if [[ "${FROM_SEAMLOCK:-0}" != 1 ]]; then
[[ "${SKIP_EXPORT:-0}" == 1 ]] || "$here/scripts/B.sh" export_ad.py "$BL" "$here/work/ad_body_tex.glb"
Q "$G" scripts/clips_mm9.py work/ad_body_tex.glb work/ad_c0.glb scripts/roles_dv.json work/clips.json | tail -1 | cut -c1-260
Q "$G" scripts/posture_dv.py work/ad_c0.glb work/ad_c0p.glb | tail -1 | cut -c1-120
Q "$G" scripts/half_keys.py work/ad_c0p.glb work/ad_c1.glb | tail -1
Q "$G" ../claude_shared/floor/floor_fix.py work/ad_c1.glb work/ad_c2f.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/tabard_keys.py work/ad_c2f.glb work/ad_c2t.glb work/tabard_keys.json | tail -2 | cut -c1-300
Q "$G" scripts/head_bump.py work/ad_c2t.glb work/ad_c2b.glb Death 0.4 0.62 0.95 1.25 25 | grep 0.79 || true
Q "$G" scripts/arm_clear_ad.py work/ad_c2b.glb work/ad_c2c.glb LR | grep -E "CLEAR|DEPTH|Traceback|Error" | cut -c1-260 || true
# F3 2026-12-12: a second pass on the first one's output (on the f3 forearm the first pass's own estimate read the left
# hand 0.6 cm in while the written keys left it 6 cm in the chest; the second pass clears it; a no-op without contact)
cp work/ad_c2c.glb work/ad_final_clips.glb    # arm_clear_ad.py writes nothing when no side touches
Q "$G" scripts/arm_clear_ad.py work/ad_c2c.glb work/ad_final_clips.glb LR work/arm_clear2.json | grep -E "CLEAR|DEPTH|Traceback|Error" | cut -c1-260 || true
# a2c: arm_clear_ad.py counts the tabard and the other hand as body and samples every Dead frame
Q "$G" scripts/hand_weights.py work/ad_final_clips.glb work/ad_final_hw.glb | tail -1
Q "$G" "$repo/tools/prepare_actor_glb.py" work/ad_final_hw.glb export/${n}_runtime_lod0.glb | tail -1 | cut -c1-160
SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 "$here/scripts/B.sh" build_actor_lods.py "$here/export/${n}_runtime_lod0.glb" "$here/export/${n}_lods.glb" --mesh-node $N --max-influences 4
fi
Q "$G" scripts/lod1_seamlock.py export/${n}_lods.glb export/${n}_lods_sl.glb | grep SEAMLOCK | cut -c1-200
Q "$G" scripts/shrink_shadow_lods.py export/${n}_lods_sl.glb export/${n}_lods_shadowfix.glb $N | tail -1 | cut -c1-160
Q "$G" ../claude_shared/region_variants.py export/${n}_lods_shadowfix.glb work/ad_tiers.glb textures/ad_ramps.json \
  --extra Archdevil openyamm_specular=0 --extra Archdevil pbr.metallicFactor=0 | tail -1 | cut -c1-160
Q "$G" ../claude_shared/floor/floor_fix.py work/ad_tiers.glb work/ad_floor.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/fix_winding.py work/ad_floor.glb work/ad_wound.glb | tail -1 | cut -c1-120
Q "$G" ../claude_shared/emission.py work/ad_wound.glb export/${n}.glb --material ArchdevilHead_ --mask textures/ad_head_emission_mask.png \
  --color ad_a=1.0,0.62,0.12 --strength ${EMIT:-0.9} --gamma 1.6 --pulse 0.25,1.4 | tail -1 | cut -c1-160
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/${n}.glb | tail -1
python3 ../claude_shared/bone_length_audit.py export/${n}.glb | tail -2 | cut -c1-160
ls -la export/${n}.glb
[[ "${LADDER_SKIP:-0}" == 1 ]] || bash "$here/scripts/lods_ladder_ad.sh"
bash scripts/corpse_fix.sh export/${n}.glb work/ad_grounded.glb
mv work/ad_grounded.glb export/${n}.glb
