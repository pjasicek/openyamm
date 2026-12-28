#!/usr/bin/env bash
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus
set -e; $P/../claude_shared/gltf_venv/bin/python $P/scripts/panelfix.py > $P/work/tmp/fix4.txt 2>&1
$P/scripts/solve_all.sh > $P/work/tmp/solve4.txt 2>&1
$P/scripts/paint.sh compose > $P/work/tmp/comp4.txt 2>&1

for g in Body Head Bow; do grep -q Traceback $P/work/logs/compose_$g.log && echo "compose $g FAILED"; done; echo done
