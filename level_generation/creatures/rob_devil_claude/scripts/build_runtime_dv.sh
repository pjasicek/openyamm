#!/usr/bin/env bash
# Runtime GLB of the Baa devil (pilot candidate; install is not part of this script):
# textured export -> whip moved into the solved fist -> MM9 STAGE1DEMON clips -> upright posture layer -> half-joint helpers -> fist -> floor pre-pass (whip hidden) -> Death head clearance -> whip lash simulation -> Death arm bump -> hand weight clusters -> prepare -> LODs
# -> shadow fix -> tier ramps -> floor -> winding -> emission (whip and eyes) -> corpse fix -> bone audit.
# Usage: scripts/build_runtime_dv.sh [blend, default work/uv_v1.blend]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; n=rob_devil; N=BaaDevil
BL="${1:-$here/work/uv_v1.blend}"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
GRIP=${GRIP:-$here/work/grip_v2.json}     # the whip in a closed fist (grip_solve_dv.py, user feedback 2026-12-11)
[[ -n "${SKIP_EXPORT:-}" ]] || "$here/scripts/B.sh" export_dv.py "$BL" "$here/work/dv_body_tex.glb"
cd "$here"
Q "$G" scripts/grip_solve_dv.py apply work/dv_body_tex.glb work/dv_body_grip.glb "$GRIP" | tail -1
Q "$G" scripts/clips_mm9.py work/dv_body_grip.glb work/dv_c0.glb scripts/roles_dv.json work/clips.json | tail -1 | cut -c1-260
Q "$G" scripts/posture_dv.py work/dv_c0.glb work/dv_c0p.glb | tail -1 | cut -c1-120
Q "$G" scripts/half_keys.py work/dv_c0p.glb work/dv_c1.glb | tail -1
Q "$G" scripts/fist_dv.py keys work/dv_c1.glb work/dv_c2.glb "$GRIP" | tail -1
Q "$G" scripts/prefloor.py hide work/dv_c2.glb work/dv_c2h.glb | tail -1
Q "$G" ../claude_shared/floor/floor_fix.py work/dv_c2h.glb work/dv_c2f.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/prefloor.py show work/dv_c2f.glb work/dv_c2g.glb | tail -1
Q "$G" scripts/head_bump.py work/dv_c2g.glb work/dv_c2b.glb Death 0.4 0.62 0.95 1.25 25 | grep 0.79
Q "$G" scripts/whip_keys.py work/dv_c2b.glb work/dv_c3.glb scripts/whip_cfg.json work/whip_keys.json | tail -1 | cut -c1-300
Q "$G" scripts/arm_bump.py work/dv_c3.glb work/dv_final_clips.glb Death:L | grep -E "BUMP|Traceback|Error" | cut -c1-170
Q "$G" scripts/hand_weights.py work/dv_final_clips.glb work/dv_final_hw.glb | tail -1
Q "$G" "$repo/tools/prepare_actor_glb.py" work/dv_final_hw.glb export/${n}_runtime_lod0.glb | tail -1 | cut -c1-160
SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 "$here/scripts/B.sh" build_actor_lods.py "$here/export/${n}_runtime_lod0.glb" "$here/export/${n}_lods.glb" --mesh-node $N --max-influences 4
Q "$G" scripts/shrink_shadow_lods.py export/${n}_lods.glb export/${n}_lods_shadowfix.glb $N | tail -1 | cut -c1-160
Q "$G" ../claude_shared/region_variants.py export/${n}_lods_shadowfix.glb work/dv_tiers.glb textures/dv_ramps.json \
  --extra BaaDevil openyamm_specular=0 --extra BaaDevil pbr.metallicFactor=0 | tail -1 | cut -c1-160
Q "$G" ../claude_shared/floor/floor_fix.py work/dv_tiers.glb work/dv_floor.glb $(cat scripts/floor_ops.txt 2>/dev/null) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/fix_winding.py work/dv_floor.glb work/dv_wound.glb | tail -1 | cut -c1-120
Q "$G" ../claude_shared/emission.py work/dv_wound.glb export/${n}.glb --material BaaDevil_ --mask textures/dv_emission_mask.png \
  --color dv_a=1.0,0.42,0.06 --color dv_b=1.0,0.10,0.03 --color dv_c=1.0,0.78,0.32 --strength ${EMIT:-0.9} --gamma 1.6 --pulse 0.25,1.4 | tail -1 | cut -c1-160
if [[ -f textures/dv_head_basecolor.png ]]; then     # the 1K head set: its eyes glow as the body's did
  mv export/${n}.glb work/dv_emit_body.glb
  Q "$G" ../claude_shared/emission.py work/dv_emit_body.glb export/${n}.glb --material BaaDevilHead_ --mask textures/dv_head_emission_mask.png \
    --color dv_a=1.0,0.42,0.06 --color dv_b=1.0,0.10,0.03 --color dv_c=1.0,0.78,0.32 --strength ${EMIT:-0.9} --gamma 1.6 --pulse 0.25,1.4 | tail -1 | cut -c1-160
fi
# audit lane F2 (2026-12-12): the corpse on the floor (scripts/corpse_fix.sh: Death/Dead keys, helpers, whip)
mv export/${n}.glb work/dv_pre_corpse.glb
bash scripts/corpse_fix.sh work/dv_pre_corpse.glb export/${n}.glb
# audit lane F1 (2026-12-12): the fist of $FIST (default work/grip_v3.json, tighter than r6's) in every clip, again
# after the corpse keys (they carry the r6 fist into Death and Dead); the handle stays where $GRIP put it
mv export/${n}.glb work/dv_pre_fist_f1.glb
Q "$G" scripts/fist_dv.py keys work/dv_pre_fist_f1.glb export/${n}.glb "${FIST:-$here/work/grip_v3.json}" | tail -1
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/${n}.glb | tail -1
python3 ../claude_shared/bone_length_audit.py export/${n}.glb | tail -2 | cut -c1-160
ls -la export/${n}.glb
# far LODs: the LOD playbook ladder (own unwrap and maps for LOD2/LOD3; 0 faces off their charts), shadow feet, winding
bash "$here/scripts/lods_ladder_dv.sh"
