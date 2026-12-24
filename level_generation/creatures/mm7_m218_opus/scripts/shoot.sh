#!/usr/bin/env bash
# shoot.sh <name> [LODs]: the cooked candidate in the game with every LOD forced, with faces
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus; n=$1; export TMPDIR=$P/work/tmp
for l in ${2:-0 1 2 3}; do { python3 -B $P/scripts/ingame.py $P ${n}_lod$l --world mm7 --ids 250,251,252 --cand --lod $l --face 95 --turn ${TURN:-0,180,60} 2>&1 | tail -1; grep -h "load failed" $P/review/ingame/${n}_lod$l/game.log; } & done; wait
