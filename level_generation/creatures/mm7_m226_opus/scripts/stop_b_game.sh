#!/usr/bin/env bash
# stop_b_game.sh <run>: every in-game sequence of the candidate, two at a time -> review/ingame/<run>_*, sheets review/B_ingame_*.png (the installed model is review/ingame/before*, mm7_m406 is review/ingame/m406)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus; n=$1; R=$P/review/ingame
run() { python3 -B $P/scripts/ingame.py $P $1 --world mm7 --ids ${IDS:-256,257,258} "${@:2}" > $P/work/logs/game_$1.log 2>&1; echo "$1 $(grep exit $P/work/logs/game_$1.log)"; grep -h "load failed" $R/$1/game.log; }
run $n --cand & run ${n}_look --cand --look & wait; run ${n}_fight --cand --fight & run ${n}_back --cand --turn 180,150,-120 & wait; run ${n}_lod1 --cand --lod 1 & run ${n}_lod2 --cand --lod 2 & wait; run ${n}_lod3 --cand --lod 3 & run ${n}_dead --cand --dead & wait
[[ -f $R/m406/01-close.png ]] || IDS=403,404,405 run m406
$P/../claude_shared/gltf_venv/bin/python -B $P/scripts/game_sheets.py $n
