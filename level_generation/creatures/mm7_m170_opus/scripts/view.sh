#!/usr/bin/env bash
# view.sh <out.png> <tiers> spec ... : view.py on work/lod0.glb (GLB=other file), this PC; SRV=1 the second machine
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus; export TMPDIR=$D/work/tmp; l=$D/work/logs/view_$(basename "$1").log; [ -n "$SRV" ] || export LOCAL=1
bash $D/scripts/remote.sh /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $D/scripts/view.py -- ${GLB:-$D/work/lod0.glb} "$@" > $l 2>&1; c=$?; grep "^VIEW" $l || tail -5 $l; exit $c
