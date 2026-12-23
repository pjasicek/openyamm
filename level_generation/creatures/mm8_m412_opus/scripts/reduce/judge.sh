#!/usr/bin/env bash
# judge.sh <far cand> <name> <body npz:target> <head npz:target> [levels] [shadow0 shadow1]; SWORD=<glb>: with this cutlass: far levels of <far cand> + LOD1 by lod1.py -> cand/<name>; game film, numbers and sheets against the installed model
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; M=$C/mm8_m412_opus; S=$C/mm6_lch_opus/scripts/reduce; W=$M/work/reduce; Q=$W/qem; L=${5:-3,2,1}; export OPENBLAS_NUM_THREADS=2
{ python3 -B $M/scripts/reduce/lod1.py $W/cand/$1/mm8_m412.glb $W/cand/$2/mm8_m412.glb $Q/$3 $Q/$4 ${6:+$Q/$6} ${7:+$Q/$7}
python3 -B $S/bench.py $M $W/cand/$2/mm8_m412.glb $2 --levels $L --up ${SWORD:+--weapon mm8_m412_cutlass.glb=$SWORD}; python3 -B $S/compare.py $M old $2 --levels $L --sheet $2; python3 -B $S/compare.py $M old $2 --pop --levels $L; } > $W/logs/$2.log 2>&1; cat $W/logs/$2.log
