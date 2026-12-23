#!/usr/bin/env bash
# ear_shots.sh <before|after>: the INSTALLED model, LOD1 to LOD3 forced, one body from the front, one from the side, one from the back -> review/ingame/ears_<name>_lod<n>; cooked_check before and after
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus; export TMPDIR=$P/work/tmp
check() { date +%H:%M:%S; python3 -B $P/../opus_wave/cooked_check.py; sha256sum /home/pjasicek/github/OpenYAMM/assets_dev/worlds/mm8/models/mm8_m428.glb | cut -c1-16; }
check
for l in 1 2 3; do for k in 1 2 3; do timeout 420 python3 -B $P/scripts/ingame.py $P ears_$1_lod$l --world mm8 --ids 22,23,24 --lod $l --turn 0,90,180 --size .75 ${@:2} | tail -1 && break; done; done
check
