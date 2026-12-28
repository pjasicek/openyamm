#!/bin/bash
# last.sh: the last round from work/before_last: shape, blow, cloth, hands, tucked skin, frozen copies for the paint, grey export, all gates, see-through and contact checks
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra; K=$P/scripts/claude; PY=$P/../claude_shared/gltf_venv/bin/python; W=$P/work/claude; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
$PY -W ignore $K/last_shape.py notuck; $PY $K/attack.py ax1; $PY $K/panels.py; $PY $K/last_clips.py; $PY $K/last_tuck.py again; $PY -W ignore $K/last_shape.py freeze; cp $W/bill.npz $P/work/tex/frozen/bill.npz; $PY $K/last_fur.py
$PY $K/export.py > /dev/null; $PY $K/export.py bill > /dev/null; $PY $K/low_point.py $W/clips.npz; $PY $K/holds.py $W/clips.npz | cut -c1-150
bash $K/gates.sh $PY $P > $W/gates/all.txt 2>&1 || true; grep -a "FAILED" $W/gates/all.txt || echo "no gate script failed"; grep -a "^mm7_7m452" $W/gates/all.txt; tail -n 1 $W/gates/gait.txt
bash $K/holes.sh $P/export/mm7_7m452.glb $W/gates/holes.txt & $PY $K/clash.py $W/clips.npz > $W/gates/clash.txt 2>&1 & wait
$PY $K/spike_clash.py $W/clips.npz > $W/gates/spike.txt 2>&1; $PY $K/backs.py $W/clips.npz > $W/gates/backs.txt 2>&1; $PY $K/turns.py $W/clips.npz all "((30,-30),(15,-15))" > $W/gates/turns.txt 2>&1; $PY $K/turns_death.py $W/clips.npz Death "((30,-30),(15,-15))" > $W/gates/turns_death.txt 2>&1; $PY $P/../opus_wave/work/forearm_turn.py $P/export/mm7_7m452.glb > $W/gates/forearm.txt 2>&1; echo LASTDONE
