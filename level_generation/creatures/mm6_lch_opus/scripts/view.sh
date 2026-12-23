#!/usr/bin/env bash
# view.sh <out.png> <tiers> spec ... : view.py on work/lod0.glb, second machine first. RES=pixels per picture
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; W=$D/../opus_wave; export TMPDIR=$D/work/tmp; l=$D/work/logs/view_$(basename "$1").log; A=(env RES=${RES:-560} /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $D/scripts/view.py -- $D/work/lod0.glb "$@")
$W/on_server.sh "${A[@]}" > $l 2>&1; c=$?; [ $c = 75 ] && { $W/heavy3.sh 6 "${A[@]}" > $l 2>&1; c=$?; }; grep "^VIEW" $l || tail -5 $l; exit $c
