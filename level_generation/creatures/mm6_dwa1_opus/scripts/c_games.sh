#!/usr/bin/env bash
# c_games.sh "<run> <options of ingame.py>" ...: game runs from the private copy, three at once
P=$(dirname "$(dirname "$(readlink -f "$0")")"); i=0
for x in "$@"; do set -- $x; n=$1; shift; w="--world mm6 --ids 520,521,522"; [[ $n == m406* ]] && w="--world mm7 --ids 403,404,405"; timeout 500 python3 -B $P/scripts/ingame.py $P $n $w "$@" 2>&1 | tail -4 & i=$((i+1)); [[ $((i % 3)) == 0 ]] && wait; done; wait
