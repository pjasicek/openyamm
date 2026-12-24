#!/usr/bin/env bash
# game.sh <tag>: compose -> GLB -> private candidate (work/cand, nothing installed) -> game pictures review/ingame/<tag>_a|b|f|s|w (stand, sides, faces, open cloak close, fight) -> sheets review/stopP_*.png
set -e; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_thf_opus; t=$1; I="python3 -B $P/scripts/ingame.py $P"; A="--world mm6 --ids 637,637,637 --cand"
bash $P/../opus_wave/heavy3.sh 12 bash $P/scripts/build.sh compose 2>&1 | grep -i "WROTE\|error"
cp --remove-destination $P/work/lod0.glb $P/export/mm6_thf.glb; bash $P/scripts/candidate.sh
$I ${t}_a $A --turn 0,40,180; $I ${t}_b $A --turn 90,270,320; $I ${t}_f $A --turn 0,35,325 --face 75; $I ${t}_s $A --turn 0,30,330 --face 185; $I ${t}_w $A --fight
python3 $P/scripts/stop_p.py $t
