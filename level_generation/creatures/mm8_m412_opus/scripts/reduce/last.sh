#!/usr/bin/env bash
# last.sh <name> : the final file cand/<name> once more: game film of LOD3 to LOD1 with its cutlass (into the run folder z), numbers, sheets, see-through -> work/reduce/logs/last_<name>.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus; S=$P/scripts/reduce; L=$P/../mm6_lch_opus/scripts/reduce; W=$P/work/reduce; N=$W/cand/$1/mm8_m412.glb
{ python3 -B $L/bench.py $P $N z --recook --levels 3,2,1 --up --weapon mm8_m412_cutlass.glb=$W/cand/$1/mm8_m412_cutlass.glb
python3 -B $L/compare.py $P old z --levels 3,2,1 --sheet $1; python3 -B $L/compare.py $P old z --pop --levels 3,2,1; echo FILMDONE
for l in 3 2 1; do bash $S/see_seq.sh $N $1$l LOD$l; done; echo ALLDONE; } > $W/logs/last_$1.log 2>&1
