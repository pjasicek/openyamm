#!/usr/bin/env bash
# Runtime GLB of the Horned Demon (pilot candidate; install is not part of this script):
# textured export -> MM9 GEZZAMPT clips -> head-butt pitch -> half-joint helpers -> tail keys -> arm bumps -> prepare
# -> LODs -> shadow fix -> tier ramps -> floor -> winding -> emission -> gutter fill -> bone audit.
# Usage: scripts/build_runtime.sh [blend, default work/uv_v1.blend]
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; n=rob_horned_demon; N=HornedDemon
BL="${1:-$here/work/uv_v1.blend}"
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
"$here/scripts/B.sh" export_hd.py "$BL" "$here/work/hd_body_tex.glb"
cd "$here"
Q "$G" scripts/clips_mm9.py work/hd_body_tex.glb work/hd_c0.glb scripts/roles_hd.json work/clips.json | tail -1 | cut -c1-260
Q "$G" scripts/head_pitch.py work/hd_c0.glb work/hd_c1.glb AttackMelee ${PITCH:-0.22 Neck=14 Head=22} | tail -1 | cut -c1-200
Q "$G" scripts/posture_layer.py work/hd_c1.glb work/hd_c1p.glb | tail -1 | cut -c1-200
Q "$G" scripts/leg_ik.py work/hd_c1p.glb work/hd_c1q.glb Running "$repo/assets_source/worlds/mm9/models/mm9_gezzampt.glb" | tail -1 | cut -c1-260
Q "$G" scripts/half_keys.py work/hd_c1q.glb work/hd_c2.glb | tail -1
Q "$G" scripts/tail_keys.py work/hd_c2.glb work/hd_c3.glb scripts/tail_hd.json | tail -1 | cut -c1-260
Q "$G" scripts/arm_bump.py work/hd_c3.glb work/hd_final_clips.glb $(cat scripts/arm_jobs.txt) | grep -E "BUMP|Traceback|Error" | cut -c1-170
Q "$G" "$repo/tools/prepare_actor_glb.py" work/hd_final_clips.glb export/${n}_runtime_lod0.glb | tail -1 | cut -c1-160
SEAM_WEIGHTS=${SEAM_WEIGHTS:-0,0.3,0.6} CAP=12 "$here/scripts/B.sh" build_actor_lods.py "$here/export/${n}_runtime_lod0.glb" "$here/export/${n}_lods.glb" --mesh-node $N --max-influences 4
Q "$G" scripts/shrink_shadow_lods.py export/${n}_lods.glb export/${n}_lods_shadowfix.glb $N | tail -1 | cut -c1-160
bash scripts/materials_hd.sh "export/${n}_lods_shadowfix.glb" textures "export/${n}.glb" work
