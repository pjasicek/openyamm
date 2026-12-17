#!/usr/bin/env bash
# UV step for every tier in one heavy slot: ws_uv.py (uv_atlas on body + parts, static upload, skinned GLB), then the
# AO bake of each atlas (claude_shared/bake_creature_ao.py). Usage: heavyslot.sh 12 bash scripts/uv.sh <rev>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
repo=/home/pjasicek/github/OpenYAMM
S=level_generation/creatures/rob_water_spirit_claude/scripts
rev=$1
B() {
  local out
  out=$("$repo/tools/run_creature_blender.sh" --token 99637be3a5b7436b91728608806479cf "$@")
  local log=${out#Blender log: }
  grep -E "UV |PARTUV|SAVED|AO|Error|Traceback|line [0-9]+" "$log" | grep -v "^Warning" | cut -c1-400 || true
}
mkdir -p "$here/texturing" "$here/textures"
for t in a b c; do
  B $S/ws_uv.py "$here/work/parts_${rev}_$t.blend" "$here/work/uv_${rev}_$t.blend" \
    "$here/texturing/body_upload_${rev}_$t.glb" "$here/work/skinned_${rev}_$t.glb" "$here/work/uv_${rev}_${t}_report.json"
  B $S/open_and_run.py "$here/work/uv_${rev}_$t.blend" "$repo/level_generation/creatures/claude_shared/bake_creature_ao.py" \
    Body "$here/textures/ao_${rev}_$t.png" 0.04 2048
done
ls -la "$here/texturing/" "$here/textures/"
