#!/usr/bin/env bash
# head_try.sh <from: shape|paint|maps> <name>: one round on the head: head_quick, sheets, flat face map, close-ups in the game beside the old head -> review/<name>_*.png
set -e; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; cd $P
bash scripts/head_quick.sh $1 work/tmp/$2_q.png; python3 -B scripts/face_map.py work/maps work/tmp/$2_fm.png > /dev/null || true
bash scripts/head_show.sh $2; bash scripts/shoot.sh ${2}h near; python3 -B scripts/head_game.py old_near rc_near ${2}h_near review/$2_game.png
