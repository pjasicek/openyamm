#!/usr/bin/env bash
# mesh_gates.sh: neck, look limits, every frame, gait and the hands' paths -> work/logs/b_*.log, review/B_trajectory.png
P=$(dirname "$(dirname "$(realpath "$0")")"); C=$P/..; V=$C/claude_shared/gltf_venv/bin/python; L=$P/work/logs; mkdir -p $L
$V -W ignore $P/scripts/chin_gate.py > $L/b_chin.log 2>&1; tail -2 $L/b_chin.log
$V -W ignore $P/scripts/look_gate.py > $L/b_look.log 2>&1; grep "LOOK" $L/b_look.log
$V -W ignore $P/scripts/gate.py > $L/b_gate.log 2>&1; grep "limit\|GATE" $L/b_gate.log | cut -c1-220
$V $C/claude_shared/gait_gate.py $P/export/mm8_m472.glb | tail -6; echo "gait_gate exit ${PIPESTATUS[0]}"
$V -W ignore $P/scripts/traj.py $P/review/B_trajectory.png Attack:.67 Cast:.73 | tail -8 | cut -c1-200
