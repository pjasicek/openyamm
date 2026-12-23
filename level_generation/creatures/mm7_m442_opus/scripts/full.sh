#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp
# full.sh: everything from the body on, then clay pictures, close-ups and the motion with its gates
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus
FROM=body bash $P/scripts/run6.sh > $P/work/logs/_full.txt 2>&1; grep -E "rror|LOW|RIG|-> 1$" $P/work/logs/_full.txt | cut -c1-900; grep -qE "^== .*-> 1$" $P/work/logs/_full.txt && exit 1
bash $P/scripts/all.sh ""
$P/../claude_shared/gltf_venv/bin/python -W ignore $P/scripts/stretch.py | grep over
