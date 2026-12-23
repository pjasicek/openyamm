#!/bin/bash
# visible surface of every group, then the game mesh. low.sh [groups...]
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures; S=$D/mm6_lch_opus
G=${*:-chest pelvis head jaw calf thigh forearm upperarm hand wing}
for g in $G; do echo $g; done | xargs -P 4 -I{} sh -c "python3 $S/scripts/visible.py {} > $S/work/logs/v_{}.log 2>&1"
grep -il "error" $S/work/logs/v_*.log
$D/claude_shared/meshlab_venv/bin/python -W ignore $S/scripts/low.py > $S/work/logs/low.log 2>&1
tail -n 75 $S/work/logs/low.log
