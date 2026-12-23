#!/usr/bin/env bash
# try.sh <candidate> : far.sh, then look.sh
set -e
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus/scripts/reduce
bash $S/far.sh $1 > $S/../../work/reduce/cand/$1/far.log 2>&1 || { tail -5 $S/../../work/reduce/cand/$1/far.log; exit 1; }
grep "_LOD[23]:\|FAIL" $S/../../work/reduce/cand/$1/far.log
bash $S/look.sh $1
