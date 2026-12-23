#!/usr/bin/env bash
# round.sh <base> <far candidate> <name> '<json>' : new budget file, far build, assembled candidate, LOD2/LOD3 film, boots, test 2, see-through -> work/logs/rd_<name>.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; S=$P/scripts/reduce; C=$P/work/reduce/cand
{ python3 $S/mk.py $1 $2 "$4"; bash $S/try.sh $2 | grep -v png; for L in 2 3; do OPENBLAS_NUM_THREADS=2 $P/../lod_repair_claude/venv/bin/python -B $S/bootpix.py $L $C/$2/mm6_lch.glb | grep -v LOD0; done; bash $S/assemble.sh $2 $3 | tail -8; bash $S/farcheck.sh $3; } > $P/work/logs/rd_$3.log 2>&1
