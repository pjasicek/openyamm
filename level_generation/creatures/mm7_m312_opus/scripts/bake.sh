#!/usr/bin/env bash
# bake.sh [Head|Body ...] : normals, numbers and AO of the sets (default both)
set -uo pipefail
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m312_opus; export TMPDIR=$D/work/tmp; p=()
for s in ${@:-Head Body}; do /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python $D/scripts/bake.py -- $s > $D/work/logs/bake_$s.log 2>&1 & p+=($!); done
r=0; for x in ${p[@]}; do wait $x || r=1; done; grep -h "BAKED\|NO HIGH\|Error" $D/work/logs/bake_*.log; exit $r
