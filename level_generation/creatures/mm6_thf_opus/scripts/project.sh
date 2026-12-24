#!/usr/bin/env bash
# project.sh "set set" "set" ...: project.py for painted sets, every argument a process of its own. Through heavy3.sh 12.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_thf_opus; export TMPDIR=$P/work/tmp OPENBLAS_NUM_THREADS=4; n=0
for a in "$@"; do n=$((n+1)); $P/../claude_shared/gltf_venv/bin/python -W ignore $P/scripts/project.py $a > "$P/work/logs/pj_$n.log" 2>&1 & done; wait
for i in $(seq $n); do cat $P/work/logs/pj_$i.log; done
