#!/bin/bash
# gates.sh: holes in every clip and the look corners, from work/export (Blender)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m398_opus; G=$P/scripts/gates; L=$P/work/export/mm7_m398.glb
if [ -z "${WAVE_HEAVY:-}" ]; then exec "$P/../opus_wave/wave_heavy.sh" g 8 "$0" "$@"; fi
b() { /snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P "$@" 2>&1 | grep -vE "^Blender|^$|Read|Saved|quit|Time:|^Fra"; }
b $G/see_through.py -- $L Standing Walking Running Sprint > $P/work/tmp/see1.txt &
b $G/see_through.py -- $L Attack Hit Fidget Death > $P/work/tmp/see2.txt &
b $G/look_check.py -- $L $P/work/film/look.png --turns "0,0;45,0;-45,0;45,-12;-45,-12;45,25;-45,25;0,25;0,-12;45,-16" --cols 5 --size 480 > $P/work/tmp/look.txt & wait
