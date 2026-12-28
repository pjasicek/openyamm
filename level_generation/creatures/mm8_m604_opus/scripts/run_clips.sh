#!/bin/bash
# run_clips.sh <names...>: each clip as its own process, OUT t_<name>.npz, logs in work/logs
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus
for c in "$@"; do OUT=t_$c $P/py clips.py $c > $P/work/logs/t_$c.log 2>&1 & done
wait
$P/py join.py "$@"
