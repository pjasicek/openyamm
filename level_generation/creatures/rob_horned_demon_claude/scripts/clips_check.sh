#!/usr/bin/env bash
# Untextured clips (quick.sh) + motion audit vs MM9 + arm and hand gate. Usage: clips_check.sh <tag>
# Log: review/motion_try/<tag>.txt (+ _arm.txt)
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
bash "$here/scripts/neck_try.sh" "$here/work/uv_v2.blend" "$1"
NOCLOTH=1 "$G" "$here/scripts/arm_hand_gate.py" "$here/work/$1_clips.glb" "$here/review/motion_try/$1_arm.json" --side L=' L ' --side R=' R ' --outer-only --exact 2>&1 | grep -v Unexpected > "$here/review/motion_try/$1_arm.txt"
