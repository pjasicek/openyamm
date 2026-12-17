#!/usr/bin/env bash
# Untextured gate build: blend -> GLB (no clips) -> MM9 GEZZAMPT clips by role -> half-joint keys -> tail follow-through.
# Usage: scripts/quick.sh <blend> <tag>     (writes work/<tag>_body.glb, work/<tag>_clips.glb)
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
BL="$1"; T="$2"
"$here/scripts/B.sh" export_quick.py "$BL" "$here/work/${T}_body.glb"
cd "$here"
"$G" scripts/clips_mm9.py "work/${T}_body.glb" "work/${T}_clips0.glb" scripts/roles_hd.json "work/${T}_clips.json" 2>&1 | grep -v Unexpected | tail -3 | cut -c1-300
"$G" scripts/head_pitch.py "work/${T}_clips0.glb" "work/${T}_clips0p.glb" AttackMelee ${PITCH:-0.22 Neck=14 Head=22} 2>&1 | tail -1 | cut -c1-300
"$G" scripts/posture_layer.py "work/${T}_clips0p.glb" "work/${T}_clips0u.glb" 2>&1 | tail -1 | cut -c1-200
"$G" scripts/leg_ik.py "work/${T}_clips0u.glb" "work/${T}_clips0k.glb" Running /home/pjasicek/github/OpenYAMM/assets_source/worlds/mm9/models/mm9_gezzampt.glb 2>&1 | tail -1 | cut -c1-260
"$G" scripts/half_keys.py "work/${T}_clips0k.glb" "work/${T}_clips1.glb" 2>&1 | tail -1 | cut -c1-200
"$G" scripts/tail_keys.py "work/${T}_clips1.glb" "work/${T}_clips2.glb" scripts/tail_hd.json 2>&1 | tail -1 | cut -c1-300
"$G" scripts/arm_bump.py "work/${T}_clips2.glb" "work/${T}_clips.glb" $(cat scripts/arm_jobs.txt) 2>&1 | grep -E "BUMP|Traceback|Error" | cut -c1-170
ls -la "work/${T}_clips.glb"
