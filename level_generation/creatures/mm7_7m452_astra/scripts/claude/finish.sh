#!/bin/bash
# finish.sh: the chosen blow -> skirt panels, floor -> export of body and billhook -> all gates (work/claude/gates/all.txt)
set -eu
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra; K=$P/scripts/claude; PY=$P/../claude_shared/gltf_venv/bin/python; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
$PY $K/attack.py ax1; $PY $K/panels.py; $PY $K/export.py > /dev/null; $PY $K/export.py bill > /dev/null; $PY $K/low_point.py $P/work/claude/clips.npz; $PY $K/holds.py $P/work/claude/clips.npz | grep -v "^Dea" | cut -c1-150
bash $K/gates.sh $PY $P > $P/work/claude/gates/all.txt 2>&1 || true; grep -a "FAILED" $P/work/claude/gates/all.txt || echo "no gate script failed"; grep -a "^mm7_7m452" $P/work/claude/gates/all.txt; tail -n 1 $P/work/claude/gates/gait.txt
