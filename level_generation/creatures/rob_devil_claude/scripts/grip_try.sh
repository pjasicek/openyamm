#!/usr/bin/env bash
# Try a grip variant: BUTT_PAST=<m> grip_try.sh <name> -> work/grip_<name>.json, quick clips, review/grip/sheet_<name>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_devil_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
n=$1; cd $here
"$G" scripts/grip_solve_dv.py solve work/dv_body_tex.glb work/grip_$n.json 2>&1 | grep -v Unexpected
bash scripts/grip_quick.sh work/grip_$n.json | tail -1
"$G" scripts/grip_sheet.py work/gq_4.glb review/grip/sheet_$n --hand "Bip01 R Hand" --prop Whip_Grip \
  --fingers "Bip01 R Thumb,Bip01 R Index,Bip01 R Middle,Bip01 R Ring,Bip01 R Pinky" 2>&1 | grep -v Unexpected | head -2
