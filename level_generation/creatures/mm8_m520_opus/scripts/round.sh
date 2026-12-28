#!/usr/bin/env bash
# round.sh <maps|grade|glb> <pictures of stop_b.sh, comma list> <game names...>: paint, cook, then Blender and game pictures; log work/logs/round.log, ends with ROUNDDONE
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m520_opus; L=$P/work/logs; m=$1; b=$2; shift 2
{ bash $P/scripts/paint.sh $m || { echo PAINTFAIL; echo ROUNDDONE; exit; }; [[ $b == - ]] || { for x in ${b//,/ }; do bash $P/scripts/stop_b.sh $x; done; } & bash $P/scripts/candidate.sh; n=("$@"); h=$(((${#n[@]} + 1) / 2)); bash $P/scripts/stop_b_game.sh g "${n[@]:0:h}" & bash $P/scripts/stop_b_game.sh g "${n[@]:h}" & wait; echo ROUNDDONE; } > $L/round.log 2>&1
