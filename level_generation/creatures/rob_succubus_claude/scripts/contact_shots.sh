#!/usr/bin/env bash
# contact_shots.sh <old viewer model> <new viewer model> <out dir> name:clip:t [...]: full-size viewer shots at the
# given moments (run_gates' worst staff-into-body frames), front and side at 0.55 m round the staff hand, for each
# model in turn (the grip viewer page holds one model, so it is rebuilt before each). Fix lane, 2026-12-12.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$R/rob_succubus_claude
G=$R/claude_shared/gltf_venv/bin/python; S=$P/scripts
old=$1; new=$2; out=$3; shift 3
for m in "$old" "$new"; do
  "$G" "$S/gripcheck_viewer.py" "$P/review/viewer" "$P/review/viewer/$m.glb" "$P/review/viewer_grip" "${m}g" | tail -1
  timeout 1200 "$G" "$S/hand_shots.py" "$P/review/viewer_grip" "${m}g" "$out/$m" "Succubus $m (free arm hidden)" \
    "$@" --views front,side --dist 0.55 2>&1 | tail -1
done
