#!/usr/bin/env bash
# games.sh: the candidate in the game: near, look, flight, and forced LODs
P=$(dirname "$(dirname "$(readlink -f "$0")")"); g() { python3 $P/scripts/ingame.py $P "$@" --world mm8 --ids 1,2,3 --cand 2>&1 | tail -1; }
g c2 & g c2_look --look & g c2_fight --fight & wait; for l in 0 1 2 3; do g c2_lod$l --lod $l & done; wait
