#!/usr/bin/env bash
# attfilm.sh: the attack with the final paint, every frame, from the front quarter and his right side -> work/tmp/af_<k>.png, then attsheet.py
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus
one() { k=$1; s=(); for f in $(seq $((k*7)) $((k*7+6))); do [ $f -le 40 ] && s+=("Attack:$f:-25:3:.0,-.1,.95:2.3" "Attack:$f:-90:3:.0,-.1,.95:2.3"); done; bash $P/scripts/tv.sh 420 $P/export/mm8_m628.glb $P/work/tmp/af_$k.png a "${s[@]}"; }
for k in 0 1 2 3 4 5; do one $k & [ $((k%2)) = 1 ] && wait; done; wait; $P/../claude_shared/gltf_venv/bin/python $P/scripts/attsheet.py
