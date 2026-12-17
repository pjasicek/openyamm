#!/usr/bin/env bash
# Two UV-coded renders (hue bands across u, then v) of the wing close-up in the staging viewer, to locate an artefact
# in the body atlas. Usage: debug_uv.sh <base glb> <shot spec for viewer_shots.mjs, e.g. wing:Standing:0:front:body:...>
set -euo pipefail
glb=$1; spec=$2
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n
CS=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared
G=$CS/gltf_venv/bin/python
V=$n/review/viewer; ST=$n/review/viewer_stage
URL=http://127.0.0.1:8912/level_generation/creatures/rob_imp_claude/n/review/viewer_stage/
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_claude/scripts/viewer_shots.mjs
for mode in u v; do
  "$G" "$n/polish/scripts/debug_uv.py" "$glb" "$n/work/debug_uv_$mode.glb" "$mode"
  "$G" "$n/scripts/viewer_variants.py" "$n/work/debug_uv_$mode.glb" "dbg$mode" 2>&1 | grep VIEWER
  VIEWER=viewer_stage python3 "$n/scripts/make_viewer_manifest.py" "dbg$mode" "imp_a=Imp A debug $mode=$V/imp_a_dbg$mode.glb" | cut -c1-60
  timeout 300 node "$S" "$URL" "$n/polish/shots_dbg$mode" "$spec" | tail -1
done
