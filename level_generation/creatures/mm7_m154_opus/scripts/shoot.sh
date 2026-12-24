#!/usr/bin/env bash
# shoot.sh <name> [LODs]: the candidate in the game (not installed): standing with faces, back, fight, look, and every LOD forced
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m154_opus; n=$1; export TMPDIR=$P/work/tmp
run() { python3 -B $P/scripts/ingame.py $P "$1" --world mm7 --ids ${IDS:-202,203,204} --cand "${@:2}" 2>&1 | grep -v Traceback | tail -3 | cut -c1-250; grep -h "load failed" $P/review/ingame/$1/game.log; }
run $n --faces 105 & run ${n}_back --turn 180,180,180 & run ${n}_fight --fight & run ${n}_look --look &
for l in ${2:-0 1 2 3}; do run ${n}_lod$l --lod $l --faces 105 & done; wait
