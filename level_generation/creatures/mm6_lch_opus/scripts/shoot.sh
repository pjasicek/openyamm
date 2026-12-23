#!/usr/bin/env bash
# shoot.sh <name> : candidate in the game: standing, fight, look, LOD 2 and 3
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; n=$1; export TMPDIR=$P/work/tmp
run() { local i; for i in 1 2 3; do once "$@" && return; done; echo "FAILED $1"; }      # the tour's console sometimes gets no text input: again
once() { python3 -B $P/scripts/ingame.py $P $1 --world mm6 --ids 568,569,570 --cand "${@:2}" 2>&1 | grep -v Traceback | tail -3 | cut -c1-250; grep -h "load failed" $P/review/ingame/$1/game.log; ls $P/review/ingame/$1/*.png > /dev/null 2>&1; }
run $n & run ${n}_fight --fight & run ${n}_look --look & run ${n}_lod2 --lod 2 & run ${n}_lod3 --lod 3 & wait
