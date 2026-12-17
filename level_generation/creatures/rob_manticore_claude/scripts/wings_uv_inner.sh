#!/usr/bin/env bash
# Manticore wings UV v2 in one heavy slot: wings_uv.py (xatlas charts) -> renders not needed -> wing AO bake.
# Usage: heavyslot.sh 12 bash scripts/wings_uv_inner.sh <rev> [uv_atlas key=value ...]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
repo=/home/pjasicek/github/OpenYAMM
S=level_generation/creatures/rob_manticore_claude/scripts
rev=$1; shift
B() {
  local out
  out=$("$repo/tools/run_creature_blender.sh" --token 0e618d825fd44190b8cd010bea517f0a "$@")
  local log=${out#Blender log: }
  grep -E "PARTUV|UV |SAVED|AO|Error|Traceback|line [0-9]+" "$log" | cut -c1-400 || true
}
B $S/wings_uv.py "$here/work/build_v1.blend" "$here/work/build_$rev.blend" "$here/texturing/wings_upload_$rev.glb" \
  "$here/work/skinned_$rev.glb" "$@"
B $S/open_and_run.py "$here/work/build_$rev.blend" "$repo/level_generation/creatures/claude_shared/bake_creature_ao.py" \
  Wings "$here/textures/ao_wings_$rev.png" 0.04 2048
ls -la "$here/texturing/wings_upload_$rev.glb" "$here/work/skinned_$rev.glb" "$here/textures/ao_wings_$rev.png"
