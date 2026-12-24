#!/usr/bin/env bash
# belly_game.sh: the belly in the game: private candidate (belly_*) beside the installed model (bellyold_*), tiers a b c turned 0, 45, -45; close (_c), three distances (_f front, _r and _l three-quarter), LOD1 to 3 -> review/ingame/
P=$(dirname "$(dirname "$(realpath "$0")")")
run() { python3 -B $P/scripts/ingame.py $P $1 --world mm8 --ids 55,56,57 "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/$1/game.log; true; }
run belly_c --cand --face 190 --turn 0,45,-45 & run bellyold_c --face 190 --turn 0,45,-45 & wait
run belly_cf --cand --face 190 & run belly_f --cand & wait
run belly_r --cand --turn 45,45,45 & run belly_l --cand --turn -45,-45,-45 & wait
run belly_1 --cand --lod 1 --face 190 --turn 0,45,-45 & run belly_2 --cand --lod 2 --face 190 --turn 0,45,-45 & wait
run belly_3 --cand --lod 3 --face 190 --turn 0,45,-45 & run bellyold_3 --lod 3 --face 190 --turn 0,45,-45 & wait
run bellyold_2 --lod 2 --face 190 --turn 0,45,-45 & run bellyold_f & wait
