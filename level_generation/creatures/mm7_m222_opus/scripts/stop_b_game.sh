#!/usr/bin/env bash
# stop_b_game.sh <run> [look|all]: in-game sequences of the cooked candidate (work/cand/cooked, mounted, nothing installed) -> review/ingame/<run>_*; the live model for comparison -> review/ingame/old*. The game's private folders lie in work/tmp/runs.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m222_opus; n=$1; export TMPDIR=$P/work/tmp/runs PYTHONDONTWRITEBYTECODE=1
run() { python3 -B $P/scripts/ingame.py $P "$1" --world ${WORLD:-mm7} --ids ${IDS:-253,254,255} "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" "$P/review/ingame/$1/game.log"; }
run ${n} --cand --face 95 & WORLD=mm6 run ${n}_dark --cand --spot dark --face 95 & run old --face 95 & wait
[ "$2" = look ] && exit
run ${n}_look --cand --look & run ${n}_fight --cand --fight & run ${n}_corpse --cand --corpse & wait
run ${n}_back --cand --turn 180,180,180 & IDS=253,403,254 run ${n}_m406 --cand & run ${n}_attack --cand --clip Attack & wait
run ${n}_walk --cand --clip Walking & run ${n}_run --cand --clip Running & run ${n}_fidget --cand --clip Fidget & wait
for l in 0 1 2; do run ${n}_lod$l --cand --lod $l --face 95 --turn 0,180,60 & done; wait
run ${n}_lod3 --cand --lod 3 --face 95 --turn 0,180,60 & for l in 2 3; do run ${n}_run$l --cand --lod $l --clip Running & done; wait
