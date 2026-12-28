#!/bin/bash
# all.sh [from step]: rebuilds body, hands, clothes, game mesh
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
s=${1:-0}
[ $s -le 0 ] && { mv -f $P/work/claude/fingers.npz $P/work/tmp/fingers_old.npz; mv -f $P/work/claude/handR.npz $P/work/tmp/handR_old.npz; $PY $K/base.py | tail -1; }
[ $s -le 1 ] && [ "$HAND" = 1 ] && $PY $K/hand.py | tail -2
[ $s -le 2 ] && { $PY $K/man.py | tail -1; }
[ $s -le 3 ] && { $PY $K/wear.py | tail -1; }
[ $s -le 4 ] && { $PY $K/wear_b.py | tail -1; }
[ $s -le 5 ] && { $PY $K/low.py | tail -4; }
[ $s -le 6 ] && { $PY $K/remap.py; }
exit 0
