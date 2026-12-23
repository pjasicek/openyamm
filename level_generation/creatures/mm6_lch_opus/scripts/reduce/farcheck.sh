#!/usr/bin/env bash
# farcheck.sh <name> : see-through LOD3 and LOD2, game film of LOD2 and LOD3, boot brightness, test 2
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; S=$P/scripts/reduce; N=$P/work/reduce/cand/$1/mm6_lch.glb
python3 -B $S/bench.py $P $N $1 --levels 3,2 --up
python3 -B $S/boots.py old2 $1 $P/work/reduce/tmp/boots_$1.png
python3 -B $S/compare.py $P old2 $1 --levels 3,2 --sheet $1
python3 -B $S/compare.py $P old2 $1 --pop --levels 3,2
for L in 3 2; do bash $S/see_seq.sh $N rd$1_$L LOD$L > /dev/null; python3 $S/see_sum.py rd$1_$L; done
echo ALLDONE
