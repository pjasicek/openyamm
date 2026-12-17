#!/usr/bin/env bash
# Eye stage 1, every Blender step in one heavy slot: base renders -> eye_build (legs off, tentacles on chain bones, one
# atlas, upload, skinned GLB) -> renders of the build -> AO bake.
# Usage: heavyslot.sh 12 bash scripts/stage1_inner.sh <rev> [key=value ...]   (eye_build.py options)
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude
repo=/home/pjasicek/github/OpenYAMM
S=level_generation/creatures/rob_eye_claude/scripts
rev=$1; shift
B() {
  local out
  out=$("$repo/tools/run_creature_blender.sh" --token 645fdcfaa36040cfa3c8b02f1a75256d "$@")
  local log=${out#Blender log: }
  grep -E "LEGS|BRAIN|TENTACLES|JOINED|PARTUV|UV |SAVED|AO|Error|Traceback|line [0-9]+" "$log" | grep -v "^Warning" \
    | cut -c1-400 || true
}
mkdir -p "$here/review/base" "$here/review/build_$rev" "$here/texturing" "$here/textures"
[[ -f "$here/review/base/v_v0.png" ]] || B $S/render_views.py "$here/work/base/mm9_eye.glb" "$here/review/base/v"
B $S/eye_build.py "$here/work/base/mm9_eye.glb" "$here/work/build_$rev.blend" "$here/texturing/upload_$rev.glb" \
  "$here/work/skinned_$rev.glb" "$here/work/build_${rev}_report.json" "$@"
B $S/render_views.py "$here/work/skinned_$rev.glb" "$here/review/build_$rev/v"
B $S/open_and_run.py "$here/work/build_$rev.blend" "$repo/level_generation/creatures/claude_shared/bake_creature_ao.py" \
  Body "$here/textures/ao_$rev.png" 0.04 2048
ls -la "$here/work/build_$rev.blend" "$here/texturing/upload_$rev.glb" "$here/work/skinned_$rev.glb" \
  "$here/textures/ao_$rev.png" 2>&1
