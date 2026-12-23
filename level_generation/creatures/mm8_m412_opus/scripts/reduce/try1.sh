#!/usr/bin/env bash
# try1.sh <name=npz:target[:own1]> ... : LOD1 candidates in the game, against the installed model (LOD0 stays) -> work/reduce/cand/<name>/, sheets/<name>_L1.png
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; M=$C/mm8_m412_opus; S=$C/mm6_lch_opus/scripts/reduce; W=$M/work/reduce
for x in "$@"; do n=${x%%=*}; IFS=: read -r f t o <<< "${x#*=}"; python3 -B $S/write_lod.py $W/before/source_mm8_m412.glb $W/cand/$n/mm8_m412.glb Pirate ${o:+--own1} --set 1=$W/qem/$f.npz:$t | grep "LOD1 "
python3 -B $S/bench.py $M $W/cand/$n/mm8_m412.glb $n --levels 1 --up; python3 -B $S/compare.py $M old $n --levels 1 --sheet $n; python3 -B $S/compare.py $M old $n --pop --levels 1; done
