#!/bin/bash
# see-through test over all clips, side by side: see.sh <glb> <tag> [LOD]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp; i=0
one() { l=$P/work/logs/see_$1_$2.log; shift 2; $W/on_server.sh /snap/bin/blender --background --factory-startup --threads 2 --python $W/see_through.py -- "$@" > $l 2>&1; [ $? = 75 ] && $W/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 2 --python $W/see_through.py -- "$@" > $l 2>&1; }
for c in "Standing Walking Running Hit" "Attack Cast" "Fidget Look Taunt" "Death Dead"; do i=$((i+1)); one $2 $i $1 $3 $c & done; wait; grep -h "SEE\|see\|Error" $P/work/logs/see_$2_?.log
