#!/bin/bash
# see_through.py on export/clay.glb in four side by side groups (one heavy place, 6 GB): work/logs/gates/see_*.txt
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; O=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave; G=${1:-$P/export/clay.glb}; L=$P/work/logs/gates; export TMPDIR=$P/work/tmp; mkdir -p $L
if [ -z "${WAVE_HEAVY:-}" ]; then exec $O/wave_heavy.sh h 6 "$0" "$@"; fi
BL=/snap/bin/blender; [ -x "$BL" ] || BL=blender
i=0; for c in "Standing Attack" "Cast Hit" "Death Dead Fidget" "Walking Walk2 Running"; do i=$((i+1)); "$BL" -b --factory-startup -t 1 --python-exit-code 1 -P $O/see_through.py -- $G LOD0 $c > $L/see_$i.txt 2>&1 & done; wait
