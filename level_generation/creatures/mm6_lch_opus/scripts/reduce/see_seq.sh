#!/usr/bin/env bash
# see_seq.sh <glb> <tag> <LODn> : see-through test over all clips like scripts/see.sh, one Blender at a time
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp; i=0
for c in "Standing Walking Running Hit" "Attack Cast" "Fidget Look Taunt" "Death Dead"; do
  i=$((i+1)); l=$P/work/logs/see_$2_$i.log
  $W/on_server.sh /snap/bin/blender --background --factory-startup --threads 4 --python $W/see_through.py -- $1 $3 $c > $l 2>&1
  [ $? = 75 ] && $W/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 4 --python $W/see_through.py -- $1 $3 $c > $l 2>&1
done
echo "$2 $3"; grep -h "SEE\|see\|Error" $P/work/logs/see_$2_?.log
