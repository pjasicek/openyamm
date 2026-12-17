#!/usr/bin/env bash
# Runtime GLB of the Magog King (T of rob_devil; install is not part of this script), the devil's r5 chain without the
# whip: textured export (mg_v1.blend: tail on the MM9 tail chain, palm socket) -> MM9 STAGE1DEMON clips -> upright
# posture layer (r5 knee, 20 deg toe-in) -> fire hand carry (FIREHAND=1) -> half-joint helpers -> floor pre-pass
# (tail hidden) -> Death head clearance -> tail floor clearance -> Death arm bump -> hand weight clusters -> prepare
# -> LODs -> shadow fix -> tier ramps (mg_ramps.json) -> floor -> winding -> eye emission (head set) -> bone audit
# -> far LOD ladder.   Usage: scripts/build_runtime_mg.sh [blend, default work/mg_v1.blend]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; n=rob_magog; N=BaaDevil
BL="${1:-$here/work/mg_v1.blend}"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen site" ; }
[[ "${SKIP_EXPORT:-0}" == 1 ]] || "$here/scripts/B.sh" export_mg.py "$BL" "$here/work/mg_body_tex.glb"
cd "$here"
Q "$G" scripts/clips_mm9.py work/mg_body_tex.glb work/mg_c0.glb scripts/roles_dv.json work/clips.json | tail -1 | cut -c1-260
Q "$G" scripts/posture_dv.py work/mg_c0.glb work/mg_c0p.glb | tail -1 | cut -c1-120
if [[ "${FIREHAND:-1}" == 1 ]]; then
  Q "$G" scripts/fire_hand.py work/mg_c0p.glb work/mg_c0h.glb | tail -2 | cut -c1-260
else
  cp work/mg_c0p.glb work/mg_c0h.glb
fi
Q "$G" scripts/half_keys.py work/mg_c0h.glb work/mg_c2.glb | tail -1
Q "$G" scripts/prefloor.py hide work/mg_c2.glb work/mg_c2h.glb Xtailbase | tail -1
Q "$G" ../claude_shared/floor/floor_fix.py work/mg_c2h.glb work/mg_c2f.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/prefloor.py show work/mg_c2f.glb work/mg_c2g.glb Xtailbase | tail -1
Q "$G" scripts/head_bump.py work/mg_c2g.glb work/mg_c2b.glb Death 0.4 0.62 0.95 1.25 25 | grep 0.79 || true
Q "$G" scripts/tail_floor.py work/mg_c2b.glb work/mg_c3.glb | tail -3 | cut -c1-400
Q "$G" scripts/arm_bump.py work/mg_c3.glb work/mg_final_clips.glb Death:L | grep -E "BUMP|Traceback|Error" | cut -c1-170 || true
Q "$G" scripts/hand_weights.py work/mg_final_clips.glb work/mg_final_hw.glb | tail -1
Q "$G" "$repo/tools/prepare_actor_glb.py" work/mg_final_hw.glb export/${n}_runtime_lod0.glb | tail -1 | cut -c1-160
SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 "$here/scripts/B.sh" build_actor_lods.py "$here/export/${n}_runtime_lod0.glb" "$here/export/${n}_lods.glb" --mesh-node $N --max-influences 4
Q "$G" scripts/shrink_shadow_lods.py export/${n}_lods.glb export/${n}_lods_shadowfix.glb $N | tail -1 | cut -c1-160
Q "$G" ../claude_shared/region_variants.py export/${n}_lods_shadowfix.glb work/mg_tiers.glb textures/mg_ramps.json \
  --extra BaaDevil openyamm_specular=0 --extra BaaDevil pbr.metallicFactor=0 | tail -1 | cut -c1-160
Q "$G" ../claude_shared/floor/floor_fix.py work/mg_tiers.glb work/mg_floor.glb $(cat scripts/floor_ops.txt) --ground-death Death Dead | tail -2 | cut -c1-200
Q "$G" scripts/fix_winding.py work/mg_floor.glb work/mg_wound.glb | tail -1 | cut -c1-120
Q "$G" ../claude_shared/emission.py work/mg_wound.glb export/${n}.glb --material BaaDevilHead_ --mask textures/mg_head_emission_mask.png \
  --color mg_a=1.0,0.72,0.16 --color mg_b=1.0,0.42,0.06 --color mg_c=1.0,0.9,0.55 --strength ${EMIT:-0.9} --gamma 1.6 --pulse 0.25,1.4 | tail -1 | cut -c1-160
Q "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" export/${n}.glb | tail -1
python3 ../claude_shared/bone_length_audit.py export/${n}.glb | tail -2 | cut -c1-160
ls -la export/${n}.glb
[[ "${LADDER_SKIP:-0}" == 1 ]] || bash "$here/scripts/lods_ladder_mg.sh"
