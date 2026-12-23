#!/usr/bin/env bash
# see_seq.sh <glb> <tag> <LODn> : see-through test over all clips, one Blender at a time -> work/reduce/see/<tag>_<i>.log, then the sum
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; W=$P/../opus_wave; export TMPDIR=$P/work/reduce/tmp; i=0
for c in "Standing Walking Running Hit" "Attack Sprint" "Fidget Look Taunt" "Death Dead"; do
  i=$((i+1)); l=$P/work/reduce/see/$2_$i.log
  $W/on_server.sh /snap/bin/blender --background --factory-startup --threads 4 --python $W/see_through.py -- $1 $3 $c > $l 2>&1
  [ $? = 75 ] && $W/heavy3.sh 4 /snap/bin/blender --background --factory-startup --threads 4 --python $W/see_through.py -- $1 $3 $c > $l 2>&1
done
grep -h Error $P/work/reduce/see/$2_?.log; python3 -B $P/scripts/reduce/see_sum.py $2 | cut -c1-600
