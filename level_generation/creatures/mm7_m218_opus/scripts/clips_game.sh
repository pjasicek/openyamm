#!/usr/bin/env bash
# clips_game.sh <run>: Attack, then Running and Death of every far level, in the game
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; n=$1
run() { python3 -B $P/scripts/ingame.py $P "$1" --world mm7 --ids 250,251,252 --cand "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; }
run ${n}_attack --clip Attack & for l in 1 2 3; do run ${n}_run$l --lod $l --clip Running & done; wait
run ${n}_fidget --clip Fidget & for l in 1 2 3; do run ${n}_death$l --lod $l --clip Death & done; wait
