#!/usr/bin/env bash
# scout.sh: the installed goblin at a few places of Emerald Island, to pick the grass spot
P=$(realpath "$(dirname "$0")/.."); builtin cd $P; i="--world mm7 --ids 271,272,273"
k=0; for a in 11300,3300,0,0 11300,3300,0,180 11300,3300,0,270 11300,2300,0,180; do k=$((k+1)); (python3 -B scripts/ingame.py . scout_g$k $i --at $a 2>&1 | tail -1 | cut -c1-200) & done
(python3 -B scripts/ingame.py . old_near $i 2>&1 | tail -1 | cut -c1-200) &
(python3 -B scripts/ingame.py . m406_near --world mm7 --ids 403,404,405 2>&1 | tail -1 | cut -c1-200) & wait
