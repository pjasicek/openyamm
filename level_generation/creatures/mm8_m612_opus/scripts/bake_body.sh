#!/usr/bin/env bash
# bake_body.sh: the body's normals in two shards and its AO, joined and cleaned
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m612_opus; cd $P; export CAP=9 LOCAL=1
for s in 0/2 1/2 ao; do bash scripts/blv.sh bake.py Body $s > work/logs/bake_Body_${s/\//_}.log 2>&1 & done; wait
grep -h "BAKED\|Error" work/logs/bake_Body_*.log; python3 scripts/bake_join.py Body 2; python3 scripts/clean_normal.py Body; python3 scripts/matcol.py Body; echo BODYBAKED
