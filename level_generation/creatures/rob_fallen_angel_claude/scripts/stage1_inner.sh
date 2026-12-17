#!/usr/bin/env bash
# Fallen Angel stage 1, every Blender step in one heavy slot (run through stage1.sh):
# fa_geom (delete, weld, robe + hair) -> renders -> uv_fa (atlas, upload) -> export_body_fa (linings, skinned body)
# -> AO bake. Usage: stage1_inner.sh <rev>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
repo=/home/pjasicek/github/OpenYAMM
S=level_generation/creatures/rob_fallen_angel_claude/scripts
rev=$1
B() {
  local out
  out=$("$repo/tools/run_creature_blender.sh" --token 2b4897b03dec49d4a1909dbc519ef79a "$@")
  local log=${out#Blender log: }
  grep -E "DELETE|BODY|JOINED|SAVED|UV done|UV_ATLAS (weld|FALLBACK)|atlas|LINING|EXPORTED|AO|Error|Traceback|line [0-9]+" \
    "$log" | grep -v "^Warning" | cut -c1-400 || true
}
B $S/fa_geom.py "$here/work/base/mm7_m150.glb" "$here/work/parts_$rev.npz" "$here/work/geom_$rev.blend" \
  "$here/work/geom_${rev}_preview.glb"
B $S/render_views.py "$here/work/geom_${rev}_preview.glb" "$here/review/geom_$rev/v"
B $S/uv_fa.py "$here/work/geom_$rev.blend" "$here/work/uv_$rev.blend" "$here/texturing/upload_$rev.glb" \
  "$here/work/uv_${rev}_report.json"
B $S/export_body_fa.py "$here/work/uv_$rev.blend" "$here/work/body_$rev.glb"
B $S/open_and_run.py "$here/work/uv_$rev.blend" "$repo/level_generation/creatures/claude_shared/bake_creature_ao.py" \
  Body "$here/textures/ao_$rev.png" 0.04 2048
ls -la "$here/work/geom_$rev.blend" "$here/work/uv_$rev.blend" "$here/texturing/upload_$rev.glb" \
  "$here/work/body_$rev.glb" "$here/textures/ao_$rev.png" 2>&1
