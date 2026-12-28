#!/usr/bin/env bash
# round.sh: colours -> model -> cooked candidate -> game pictures by day and in the dungeon, tone against the sprite
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; I="python3 -B scripts/ingame.py $P"
bash scripts/paint.sh | tail -1; bash scripts/candidate.sh | tail -1
$I day --world mm8 --ids 154,155,156 --cand | tail -1; $I dark --world mm6 --spot dark --ids 154,155,156 --cand | tail -1; python3 scripts/tone.py; echo ROUND
