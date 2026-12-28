#!/bin/bash
# full.sh [step]: build from a step, clips, exports, gates, holes, clash
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python; W1=$P/work/claude
[ -n "$1" ] && bash $K/all.sh $1 2>&1 | grep "LOD0\|Error"
bash $K/finish.sh > $W1/gates/finish.txt 2>&1
bash $K/holes.sh $P/export/mm7_7m452.glb $W1/gates/holes.txt & $PY $K/clash.py $W1/clips.npz > $W1/gates/clash.txt 2>&1 & wait
grep -v "^Dead" $W1/gates/finish.txt | cut -c1-200; cut -c1-240 $W1/gates/clash.txt; grep SEE $W1/gates/holes.txt | cut -c1-230 | head -8
