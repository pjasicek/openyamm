#!/usr/bin/env bash
# Crossbowman (lane L6b): the review round after a clip build: xb_finish.sh (export, attachments, gates, viewer, shots,
# vs_maestro, check_viewer), the grip and head sheets (xb_grip_sheets.sh) and B's shield close-up (xb_shield_close.py).
# Usage: xb_round.sh <lease token>      (log: work/l6b/build/round.txt)
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_crossbowman_claude
bash "$P/scripts/xb_finish.sh" "$P/work/l6b/clips_final.glb" "$1"
bash "$P/scripts/xb_grip_sheets.sh" "$1"
python3 "$P/scripts/xb_shield_close.py"
echo "XB_ROUND done"
