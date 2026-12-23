#!/usr/bin/env bash
# look.sh <candidate> : close software pictures old/new of head, waist and boots on LOD2 and LOD3 -> work/reduce/tmp/<cand>_*.png
set -e
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; V=$P/../lod_repair_claude/venv/bin/python; O=$P/work/reduce/before/source_mm6_lch.glb; N=$P/work/reduce/cand/$1/mm6_lch.glb; export OPENBLAS_NUM_THREADS=2
for L in 2 3; do
  $V -B $P/scripts/reduce/zoom.py $P/work/reduce/tmp/$1_head$L.png $L stand 1.45 1.95 0,90,270 $O $N
  $V -B $P/scripts/reduce/zoom.py $P/work/reduce/tmp/$1_waist$L.png $L stand 0.9 1.4 0,330,30 $O $N
  $V -B $P/scripts/reduce/zoom.py $P/work/reduce/tmp/$1_boot$L.png $L stand 0 0.6 0,30,270 $O $N
done
