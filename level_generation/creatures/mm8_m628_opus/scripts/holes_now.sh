#!/usr/bin/env bash
# holes.sh: see_through.py over every clip, three Blender processes side by side -> review/panel3_fixed/gates/see_through.txt
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m628_opus; O=$P/review/panel3_fixed/gates; mkdir -p $O
if [ -z "${WAVE_HEAVY:-}" ]; then LOCAL=1 exec "$C/opus_wave/wave_heavy.sh" g 6 bash "$0" "$@"; fi
BL=/snap/bin/blender; [ -x "$BL" ] || BL=blender
for k in "Standing Walk" "Attack" "Hit Run" "Death Fidget"; do "$BL" -b --factory-startup -t 1 -P $C/opus_wave/see_through.py -- $P/work/body.glb $k > "$O/see_${k%% *}.txt" 2>&1 & done; wait
cat $O/see_*.txt | grep -vE "^Blender|^$|Read|quit" > $O/see_through.txt; cut -c1-300 $O/see_through.txt
