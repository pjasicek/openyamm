#!/bin/bash
# body.sh: project the body's sets, merge, compose, ramps, export
export OMP_NUM_THREADS=3; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra; K=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/scripts/claude/tex; PY=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python; cd /
for g in "tunic skirt hem fleece" "chest arms hands hose" "boots belt cuffs"; do for s in $g; do $PY $K/project.py $s & done; wait; done
$PY $K/merge.py Body; $PY $K/spikes.py paint; bash $K/grade.sh
