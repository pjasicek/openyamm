#!/bin/bash
# look limits (yaw 25, pitch 15) at every corner in four clips: work/tmp/look_<clip>.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; export TMPDIR=$P/work/tmp
if [ -z "${WAVE_HEAVY:-}" ]; then exec $C/opus_wave/wave_heavy.sh h 6 bash "$0" "$@"; fi
BL=/snap/bin/blender; [ -x "$BL" ] || BL=blender
for c in Standing Walking Attack Fidget; do "$BL" -b --factory-startup -t 1 -P $C/claude_shared/look_check.py -- $P/export/clay.glb $P/work/tmp/look_$c.png --clip $c --turns "0,0;25,15;-25,15;25,-15;-25,-15" --cols 5 --size 420 > $P/work/logs/gates/look_$c.txt 2>&1 & done; wait
