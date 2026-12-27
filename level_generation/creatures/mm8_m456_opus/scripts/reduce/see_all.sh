#!/usr/bin/env bash
# see_all.sh <glb> <tag> <level ...>: see_all.py, eight jobs side by side (one per clip and level); logs work/reduce/see/<tag>_<level>_<clip>.log; run through heavy3.sh 12
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456_opus; G=$1; t=$2; shift 2; mkdir -p $P/work/reduce/see
for l in "$@"; do for c in Attack Death Fidget Hit Running Sprint Standing Walking Dead; do echo "$l $c"; done; done | xargs -P 8 -L 1 bash -c '/snap/bin/blender --background --factory-startup --threads 1 --python '$P'/scripts/reduce/see_all.py -- '$G' $0 $1 > '$P'/work/reduce/see/'$t'_$0_$1.log 2>&1'
