#!/bin/bash
# far.sh [nomesh] [nobake]: far levels, their paint, linings, both GLBs with all levels -> next/ (CAND), level gate
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra; K=$P/scripts/claude; PY=$P/../claude_shared/gltf_venv/bin/python; T=$P/work/tmp; export OPENBLAS_NUM_THREADS=3
[[ " $* " == *" nomesh "* ]] || $PY -B $K/far/far_mesh.py | cut -c1-200 || exit 1
[[ " $* " == *" nobake "* ]] || { for w in 1 2 3 club; do $PY -B $K/far/far_bake.py $w 2>&1 | tail -4 | cut -c1-300 & done; wait; }
NOLINE=1 OUT=$T/noline.glb $PY $K/tex/export.py > /dev/null && OMP_NUM_THREADS=1 $PY -B $K/far/far_line.py $T/noline.glb write | cut -c1-300 && $PY $K/tex/export.py | grep -v frames && $PY $K/tex/export.py bill ; [[ " $* " == *" nogate "* ]] || OMP_NUM_THREADS=1 JOBS=10 $PY -B $K/far/far_gate.py $P/${CAND:-next}/mm7_7m452.glb $P/work/claude/gates/far.tsv > $P/work/claude/gates/far.txt 2>&1; echo FARDONE
