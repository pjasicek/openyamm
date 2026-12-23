#!/usr/bin/env bash
# judge.sh <candidate> <levels> : game bench with level switches, numbers against the installed model, sheets
set -e
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; S=$P/scripts/reduce
python3 -B $S/bench.py $P $P/work/reduce/cand/$1/mm6_lch.glb $1 --levels $2 --up
python3 -B $S/compare.py $P old $1 --levels $2 --sheet $1
python3 -B $S/compare.py $P old $1 --pop --levels $2
