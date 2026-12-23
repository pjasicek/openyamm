#!/usr/bin/env bash
# named clips again (none = clips stay), then STOP A pictures, shared gates and both hole tests: final2.sh Hit Death
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/work/tmp
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=${S%/scripts}; C=${P%/*}
[ "$1" = none ] || $S/anim.sh "$@"; TAIL=70 LIMIT=900 $S/bl.sh see.py > $P/work/logs/see_final & $S/stop_a.sh > $P/work/logs/stop_a; $S/gates.sh | tail -5
$C/opus_wave/heavy3.sh 6 timeout 900 /snap/bin/blender --background --factory-startup --threads 4 --python $C/opus_wave/see_through.py -- $P/work/clay.glb > $P/review/see_through.txt 2>&1; wait
echo "== see.py"; head -12 $P/work/logs/see_final | cut -c1-200; echo "== see_through"; head -30 $P/review/see_through.txt | cut -c1-240
