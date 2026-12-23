#!/usr/bin/env bash
# view.sh <out.png> <tiers> spec ... : view.py on work/lod0.glb, second machine first
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus; W=$D/../opus_wave; export TMPDIR=$D/work/tmp; l=$D/work/logs/view_$(basename "$1").log; A=(/snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $D/scripts/view.py -- $D/work/lod0.glb "$@")
$D/scripts/job.sh 5 $l "${A[@]}"; c=$?; grep "^VIEW" $l || tail -5 $l; exit $c
