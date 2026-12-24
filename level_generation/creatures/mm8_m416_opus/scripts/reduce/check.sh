#!/usr/bin/env bash
# check.sh: gates and see-through of the reduced body (work/reduce/set) against the installed one -> work/reduce/set/gates.txt, see.txt
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus; O=$P/../opus_wave; W=$P/work/reduce; A=$W/before/source/mm8_m416.glb; B=$W/set/mm8_m416.glb; T=$P/work/tmp; export TMPDIR=$T
bash $P/../mm7_m170_opus/scripts/reduce/gates.sh $P $A $B > $W/set/gates.txt 2>&1 &
j=(); for n in A B; do for l in LOD2; do for c in "Attack Fidget Standing Walk2 Walking" "Death Dead Hit Jog2 Sprint"; do $O/heavy3.sh 4 timeout 1500 /snap/bin/blender -b --factory-startup --threads 3 -P $O/see_through.py -- ${!n} $l $c > "$T/rsee_${n}_${l}_${c%% *}.txt" 2>&1 & done; done; done; wait
for l in LOD2; do for n in A B; do for c in Attack Death; do echo "== $l $n $c.."; grep -h "SEE" $T/rsee_${n}_${l}_$c.txt || tail -3 $T/rsee_${n}_${l}_$c.txt; done; done; done > $W/set/see.txt
