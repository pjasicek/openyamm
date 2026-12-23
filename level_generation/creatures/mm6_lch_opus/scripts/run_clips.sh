#!/bin/bash
# clips and the gate over them: run_clips.sh [clip ...]
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus
$S/../claude_shared/gltf_venv/bin/python -W ignore $S/scripts/clips.py "$@" > $S/work/logs/clips.log 2>&1 || tail -n 4 $S/work/logs/clips.log
OPENBLAS_NUM_THREADS=1 python3 $S/scripts/gate.py "$@" > $S/work/logs/gate.log 2>&1; cut -c1-118 $S/work/logs/clips.log; grep -v "^     " $S/work/logs/gate.log
