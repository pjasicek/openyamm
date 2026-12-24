#!/bin/bash
# clips, then the mesh gate: round.sh [clip ...]; results in work/logs/clips.log and gate.log
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m472_opus; V=$P/../claude_shared/gltf_venv/bin/python
$V $P/scripts/rig_mesh.py > $P/work/logs/rig.log 2>&1 || { tail -5 $P/work/logs/rig.log; exit 1; }
$V $P/scripts/clips.py "$@" > $P/work/logs/clips.log 2>&1 || { tail -12 $P/work/logs/clips.log; exit 1; }
$V $P/scripts/gate.py "$@" > $P/work/logs/gate.log 2>&1
grep -E "clear|floor" $P/work/logs/clips.log | cut -c1-230; cut -c1-230 $P/work/logs/gate.log
