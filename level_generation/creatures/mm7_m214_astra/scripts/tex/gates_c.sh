#!/bin/bash
# gates_c.sh: all gates on the final work/cand/mm7_m214.glb; lane_e.sh server 8. gates_b.sh plus the checks of the last round (string on the fingers, room round the arrow, turn of the forearm, holes of every level on every frame)
set -u; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore"; G=$P/work/cand/mm7_m214.glb; export BOARDS=${BOARDS:-stop_c} TMPDIR=$P/work/tmp OMP_NUM_THREADS=2 PYTHONDONTWRITEBYTECODE=1; O=$P/review/claude/$BOARDS/gates; mkdir -p $O
bash $P/scripts/tex/gates_b.sh & 
for l in 0 1 2 3; do $PY $P/scripts/lod/holes_all.py $G $l > $O/holes_level$l.txt 2>&1 & done
$PY $P/scripts/cr/hook.py check > $O/string_on_hand.txt 2>&1; $PY $P/scripts/cr/arrow_gap.py > $O/arrow_gap.txt 2>&1; $PY $P/../opus_wave/work/forearm_turn.py $G > $O/forearm_turn.txt 2>&1; $PY $P/scripts/tex/levels.py > $O/levels.txt 2>&1; wait; echo GATES DONE
