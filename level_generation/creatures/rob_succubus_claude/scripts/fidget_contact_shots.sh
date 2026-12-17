#!/usr/bin/env bash
# fidget_contact_shots.sh <old viewer model> <new viewer model> <out dir>: full-size viewer shots at Fidget 1.44 s
# (run_gates' worst staff-into-body frame), front and side at 0.55 m round the staff hand, for each model in turn
# (the grip viewer page holds one model, so it is rebuilt before each). Fix lane, 2026-12-12.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$R/rob_succubus_claude
G=$R/claude_shared/gltf_venv/bin/python; S=$P/scripts
for m in "$1" "$2"; do
  "$G" "$S/gripcheck_viewer.py" "$P/review/viewer" "$P/review/viewer/$m.glb" "$P/review/viewer_grip" "${m}g" | tail -1
  timeout 900 "$G" "$S/hand_shots.py" "$P/review/viewer_grip" "${m}g" "$3/$m" "Succubus $m, Fidget 1.44 s" \
    fidget144:Fidget:1.4375 --views front,side --dist 0.55 2>&1 | tail -1
done
