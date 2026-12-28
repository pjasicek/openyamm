#!/usr/bin/env bash
# chain.sh [bake]: the paint chain from the frozen inputs (bake.py checks their checksums): bake (only when asked), project, merge, compose, export. Run through lane_e.sh.
set -e
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natf_astra/scripts; W=$S/../work; G=$W/logs
export OMP_NUM_THREADS=6 OPENBLAS_NUM_THREADS=4
if [ "${1:-}" = bake ]; then for a in Head Body Gear; do python3 $S/bake.py $a > $G/bake_$a.log 2>&1; done; fi
python3 $S/project.py face hair trunk > $G/project_a.log 2>&1 & a=$!
python3 $S/project.py cloth panel plate cords bands torc > $G/project_b.log 2>&1 & b=$!
python3 $S/project.py arms hands feet legs shield shieldin straps blade > $G/project_c.log 2>&1
wait $a; wait $b
python3 $S/merge.py > $G/merge.log 2>&1; python3 $S/plume_paint.py > $G/plume.log 2>&1; python3 $S/compose.py > $G/compose.log 2>&1; python3 $S/export.py > $G/export.log 2>&1
grep -h texels $G/project_?.log; grep -h outline $G/project_?.log | awk '{split($5,a,","); if (a[1]+0<.97) print}'; cat $G/export.log
