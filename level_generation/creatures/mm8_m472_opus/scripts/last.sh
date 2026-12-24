#!/usr/bin/env bash
# last.sh <run>: from work/lod0.glb to everything a review needs: levels, private candidate, all gates, pictures, game sheets (about 12 min). Installs nothing.
P=$(dirname "$(dirname "$(realpath "$0")")"); L=$P/work/logs; mkdir -p $L $P/work/tmp; V=$P/../claude_shared/gltf_venv/bin/python
bash $P/../opus_wave/heavy3.sh 8 $V -W ignore -B $P/scripts/lods.py > $L/lods.log 2>&1; grep "WROTE\|Error" $L/lods.log; grep -o "^LOD[123] [0-9]* " $L/lods.log
bash $P/scripts/candidate.sh > $L/cand.log 2>&1; tail -1 $L/cand.log
bash $P/scripts/final_gates.sh > $L/final_gates.log 2>&1; grep "RESULT\|PASSED\|FAIL\|triangles" $L/final_gates.log; grep -h rays $L/fin_see_LOD*.log
bash $P/scripts/mesh_gates.sh
bash $P/scripts/stop_b.sh 2>&1 | grep -i error
bash $P/scripts/stop_b_game.sh "$1"
