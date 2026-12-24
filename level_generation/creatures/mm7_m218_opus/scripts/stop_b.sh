#!/usr/bin/env bash
# stop_b.sh: everything after the paint for STOP B: levels and tiers, cooked candidate, gates, game shots, sheets (about 12 minutes). Logs work/logs/b_*.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"; L=$P/work/logs; export TMPDIR=$P/work/tmp
bash $P/scripts/lods.sh > $L/b_lods.log 2>&1 || { echo "LODS FAILED"; exit 1; }
$V $P/scripts/export.py > $L/b_export.log 2>&1; bash $P/scripts/candidate.sh > $L/b_cand.log 2>&1 || { echo "COOK FAILED"; exit 1; }
$V $P/scripts/seam_paint.py > $L/b_seam.log 2>&1
TAIL=5 bash $P/scripts/final_gates.sh > $L/b_gates.log 2>&1; bash $P/scripts/gates.sh > $L/b_own.log 2>&1
bash $P/scripts/stop_b_game.sh sb > $L/b_game.log 2>&1; bash $P/scripts/clips_game.sh sb >> $L/b_game.log 2>&1
for s in turnaround head body attack hands far; do OMP_NUM_THREADS=4 $V $P/scripts/gv.py $s > $L/gv_$s.log 2>&1 & done; wait
python3 $P/scripts/stop_b_sheets.py sb > $L/b_sheets.log 2>&1
grep "FAILED\|load failed" $L/b_game.log; echo "STOP B DONE"
