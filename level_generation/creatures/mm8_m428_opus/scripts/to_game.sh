#!/usr/bin/env bash
# to_game.sh <name> : work/lod0.glb -> LODs -> candidate -> all in-game pictures (review/ingame/<name>*)
set -e; S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/scripts; P=$S/..
bash $S/lods.sh | grep -v total; grep -h "left out\|front view\|LEVEL" $P/../lod_repair_claude/work/m428_opus/mm8_m428/repair.log | cut -c1-200
$P/../claude_shared/gltf_venv/bin/python -W ignore $S/farview.py $P/export/mm8_m428.glb $P/review/far_clay.png 1; bash $S/far_view.sh $P/review/zz_far.png; bash $S/candidate.sh | tail -1; bash $S/shoot.sh $1 | grep "exit\|failed"
