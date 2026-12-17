#!/usr/bin/env bash
# Manticore stage 1, every Blender step in one heavy slot: base renders -> ma_build (body UVs, wings mounted and rigged,
# uploads, skinned GLB) -> renders of the build -> AO bakes of the body and wings atlases.
# Usage: heavyslot.sh 12 bash scripts/stage1_inner.sh <rev> [key=value ...]   (ma_build.py options)
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
repo=/home/pjasicek/github/OpenYAMM
S=level_generation/creatures/rob_manticore_claude/scripts
rev=$1; shift
B() {
  local out
  out=$("$repo/tools/run_creature_blender.sh" --token 0e618d825fd44190b8cd010bea517f0a "$@")
  local log=${out#Blender log: }
  grep -E "BACK|WINGS|LEADING|PARTUV|UV |SAVED|AO|Error|Traceback|line [0-9]+" "$log" | grep -v "^Warning" \
    | cut -c1-400 || true
}
mkdir -p "$here/review/base" "$here/review/build_$rev" "$here/texturing" "$here/textures"
[[ -f "$here/review/base/v_v0.png" ]] || B $S/render_views.py "$here/work/base/mm7_m278.glb" "$here/review/base/v"
B $S/ma_build.py "$here/work/base/mm7_m278.glb" "$here/meshy/wings_st_v1/model_urls_glb.glb" \
  "$here/work/build_$rev.blend" "$here/texturing/body_upload_$rev.glb" "$here/texturing/wings_upload_$rev.glb" \
  "$here/work/skinned_$rev.glb" "$here/work/build_${rev}_report.json" "$@"
B $S/render_views.py "$here/work/skinned_$rev.glb" "$here/review/build_$rev/v"
for obj in Body Wings; do
  B $S/open_and_run.py "$here/work/build_$rev.blend" "$repo/level_generation/creatures/claude_shared/bake_creature_ao.py" \
    "$obj" "$here/textures/ao_${obj,,}_$rev.png" 0.04 2048
done
ls -la "$here/work/build_$rev.blend" "$here/texturing/body_upload_$rev.glb" "$here/texturing/wings_upload_$rev.glb" \
  "$here/work/skinned_$rev.glb" "$here/textures/" 2>&1
