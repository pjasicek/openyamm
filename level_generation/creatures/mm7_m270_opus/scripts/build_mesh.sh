#!/bin/bash
# All meshes of the project: build_mesh.sh [quick] (quick: only parts, low, rig)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_m270_opus; export OMP_NUM_THREADS=4; L=$P/work/logs
if [ "$1" != quick ]; then for x in arm hand neck; do python3 $P/scripts/bones.py $x > $L/b_$x.txt 2>&1 & done; python3 $P/scripts/skull.py fine > $L/b_skull.txt 2>&1 & fi
python3 $P/scripts/parts.py hi > $L/b_hi.txt 2>&1 &
python3 $P/scripts/parts.py lo > $L/b_lo.txt 2>&1 &
wait; grep -l Error $L/b_*.txt
$C/claude_shared/meshlab_venv/bin/python $P/scripts/low.py && python3 $P/scripts/rig.py && python3 $P/scripts/grip_solve.py
