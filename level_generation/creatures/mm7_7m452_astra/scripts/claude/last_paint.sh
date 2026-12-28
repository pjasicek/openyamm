#!/bin/bash
# last_paint.sh: after last.sh: the body's normals, heights and occlusion again on the moved shape, spikes, tones, export to next/
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra; K=$P/scripts/claude/tex; PY=$P/../claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=6
cp $P/work/before_last/bake_Body.npz $P/work/tex/bake_Body.npz 2>/dev/null; $PY $K/bake.py Body && $PY $K/spikes.py paint && bash $K/grade.sh
