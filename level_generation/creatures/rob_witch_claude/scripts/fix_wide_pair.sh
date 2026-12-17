#!/usr/bin/env bash
# fix_wide_pair.sh <project dir> <old model id> <new model id> <out dir> <title prefix>: the grip viewer page holds one
# model (gripcheck_viewer.py rewrites its manifest), so make it for each model in turn and take fix_wide_shots.sh
# of it before the next (fix lane, 2026-12-12). Ends with the new model's grip viewer in place.
set -uo pipefail
P=$1; old=$2; new=$3; out=$4; title=$5
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures
G=$R/claude_shared/gltf_venv/bin/python; S=$R/rob_succubus_claude/scripts
for m in "$old" "$new"; do
  "$G" "$S/gripcheck_viewer.py" "$P/review/viewer" "$P/review/viewer/$m.glb" "$P/review/viewer_grip" "${m}g" | tail -1
  bash "$R/rob_witch_claude/scripts/fix_wide_shots.sh" "$P" "${m}g" "$out/wide_$m" "$title $m, wide"
done
