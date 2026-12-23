#!/usr/bin/env bash
# shoot.sh <name> : candidate in the game: standing, fight, look, LOD 2 and 3
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus; n=$1; export TMPDIR=$P/work/tmp
run() { python3 -B $P/scripts/ingame2.py $P $1 --world mm7 --ids 214,215,216 --cand "${@:2}" 2>&1 | grep -v Traceback | tail -3 | cut -c1-250; grep -h "load failed" $P/review/ingame/$1/game.log; }
run $n & run ${n}_fight --fight & run ${n}_look --look & run ${n}_lod2 --lod 2 & run ${n}_lod3 --lod 3 & wait
