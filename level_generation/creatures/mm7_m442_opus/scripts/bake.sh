#!/usr/bin/env bash
# bake.sh [set...]: second machine first, here if it is busy
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; [[ $# == 0 ]] && set -- Head Body Sickle
for s in "$@"; do ( CAP=6 "$P/../opus_wave/on_server.sh" /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/bake.py -- $s > $P/work/logs/bake_$s.log 2>&1; c=$?; [[ $c == 75 ]] && { CAP=10 LIMIT=1700 TAIL=50 $P/scripts/b.sh "bake.py $s" > $P/work/logs/bake_$s.log 2>&1; c=$?; }; echo "$s $c"; grep -E "BAKED|rror" $P/work/logs/bake_$s.log ) & done; wait; ls -la $P/work/*_normal.png $P/work/*_ao.png
