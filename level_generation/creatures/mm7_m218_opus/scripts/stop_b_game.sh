#!/usr/bin/env bash
# stop_b_game.sh <run>: every in-game sequence of the cooked candidate -> review/ingame/<run>_*; the installed model's shots are in before, before_fight, old_corpse; mm7_m406 for size
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; n=$1; export TMPDIR=$P/work/tmp
run() { python3 -B $P/scripts/ingame.py $P "$1" --world mm7 --ids ${IDS:-250,251,252} "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" "$P/review/ingame/$1/game.log"; }
run ${n} --cand --face 95 & run ${n}_look --cand --look & run ${n}_fight --cand --fight & wait
run ${n}_corpse --cand --corpse & run old_corpse --corpse & run ${n}_back --cand --turn 180,180,180 & IDS=250,403,251 run ${n}_m406 --cand & wait
for l in 1 2 3; do run ${n}_lod$l --cand --lod $l --face 95 --turn 0,180,60 & done; run ${n}_lod0 --cand --lod 0 --face 95 --turn 0,180,60 & wait
