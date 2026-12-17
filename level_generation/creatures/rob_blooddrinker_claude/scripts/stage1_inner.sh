#!/usr/bin/env bash
# Blooddrinker stage 1, every Blender step in one heavy slot: base renders -> bd_build (body UVs, wings mounted,
# rigged and unwrapped, uploads, skinned GLB) -> renders of the assembled rest pose. Usage: stage1_inner.sh <rev> [k=v]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude
repo=/home/pjasicek/github/OpenYAMM
S=level_generation/creatures/rob_blooddrinker_claude/scripts
rev=$1; shift
B() {
  local out
  out=$("$repo/tools/run_creature_blender.sh" --token 8092281d7f7b424099cfd879f735d4df "$@")
  local log=${out#Blender log: }
  grep -E "BACK|WINGS|LEADING|UV |SAVED|Error|Traceback|line [0-9]+" "$log" | cut -c1-500 || true
}
[[ -f "$here/review/base/v_v0.png" ]] || B $S/render_views.py "$here/work/base/mm8_m468.glb" "$here/review/base/v"
B $S/bd_build.py "$here/work/base/mm8_m468.glb" "$here/meshy/wings_st_v1/model_urls_glb.glb" \
  "$here/work/build_$rev.blend" "$here/texturing/body_upload_$rev.glb" "$here/texturing/wings_upload_$rev.glb" \
  "$here/work/skinned_$rev.glb" "$here/work/build_${rev}_report.json" "$@"
B $S/render_views.py "$here/work/skinned_$rev.glb" "$here/review/build_$rev/v"
ls -la "$here/work/build_$rev.blend" "$here/work/skinned_$rev.glb" "$here/review/build_$rev/" 2>&1 | tail -4
