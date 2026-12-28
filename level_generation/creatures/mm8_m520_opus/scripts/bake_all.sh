#!/usr/bin/env bash
# bake_all.sh: normals and AO of the four texture sets, repaired, with the material maps (after freeze, uv, uv_trim). Three jobs at a time.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; cd $P; export CAP=9
one() { bash scripts/blv.sh bake.py $1 $2 > work/logs/bake_$1_${2/\//_}.log 2>&1; }
one Body 0/2 & one Body 1/2 & { one Body ao; one Rock; } & { one Head; one Trim; } & wait
grep -h "BAKED\|Error\|no detailed" work/logs/bake_*.log; ./pl bake_join.py Body 2; for s in Body Head Trim Rock; do ./pl clean_normal.py $s; ./pl matcol.py $s; done; echo ALLBAKED
