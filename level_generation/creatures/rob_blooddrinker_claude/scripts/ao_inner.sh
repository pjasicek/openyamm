#!/usr/bin/env bash
# AO bakes of the Blooddrinker build (body and wings atlases) for the gentle grade, one heavy slot.
# Usage: heavyslot.sh 12 bash scripts/ao_inner.sh <rev>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude
repo=/home/pjasicek/github/OpenYAMM
S=level_generation/creatures/rob_blooddrinker_claude/scripts
rev=$1
mkdir -p "$here/textures"
for obj in Body Wings; do
  out=$("$repo/tools/run_creature_blender.sh" --token 8092281d7f7b424099cfd879f735d4df $S/open_and_run.py \
    "$here/work/build_$rev.blend" "$repo/level_generation/creatures/claude_shared/bake_creature_ao.py" \
    "$obj" "$here/textures/ao_${obj,,}_$rev.png" 0.04 2048)
  log=${out#Blender log: }
  grep -E "AO|Error|Traceback" "$log" | cut -c1-300 || true
done
ls -la "$here/textures/"
