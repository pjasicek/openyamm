#!/bin/bash
# film.sh <clip> <views az:el,...> [step] [FRAMES]: the clip with sword and both arrows in Blender, from work/export, into work/film/<clip>_<az>.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus; S=$P/scripts
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g 6 "$0" "$@"; fi
for v in ${2//,/ }; do /snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P $S/film.py -- ${GLB:-$P/work/export/mm7_m398.glb} ${OUT:-$P/work/film} $1 ${3:-2} $v 2>&1 | grep -E "SHEET|Error|line " & done; wait
