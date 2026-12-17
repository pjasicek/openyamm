#!/usr/bin/env bash
# Grip iteration without Blender: apply the solved grip to the textured export, clips, posture, half keys, the fist,
# then the grip gate. Writes work/gq_*.glb and review/grip/gate_quick.txt
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
Q() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning" ; }
J=${1:-$here/work/grip_v2.json}
Q "$G" $here/scripts/grip_solve_dv.py apply $here/work/dv_body_tex.glb $here/work/gq_0.glb "$J" | tail -1
cd $here
Q "$G" scripts/clips_mm9.py work/gq_0.glb work/gq_1.glb scripts/roles_dv.json work/gq_clips.json | tail -1 | cut -c1-120
Q "$G" scripts/posture_dv.py work/gq_1.glb work/gq_2.glb | tail -1 | cut -c1-120
Q "$G" scripts/half_keys.py work/gq_2.glb work/gq_3.glb | tail -1
Q "$G" scripts/fist_dv.py keys work/gq_3.glb work/gq_4.glb "$J" | tail -1
Q "$G" scripts/grip_gate_dv.py work/gq_4.glb "$J" review/grip/gate_quick.txt
