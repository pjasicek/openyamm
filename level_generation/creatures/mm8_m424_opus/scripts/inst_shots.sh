#!/usr/bin/env bash
# inst_shots.sh old|new : the game shots around the install, HUD off. old = the backup mounted over the installed files, new = the installed files as they are. -> review/ingame/inst_old*, inst_new*
P=$(realpath "$(dirname "$0")/.."); m=$1; o=(); [[ $m == old ]] && o=(--old); A=Attack; K=Walking; [[ $m == old ]] && A=Walking K=Walk2      # the old rows alias the attack to the walk
one() { for t in 1 2 3; do python3 -B $P/scripts/ingame.py $P inst_$m$1 --world ${W:-mm8} --ids 19,20,21 "${o[@]}" "${@:2}" 2>&1 | tail -1 | tee $P/work/logs/inst_$m$1.txt; grep -q '^exit 0' $P/work/logs/inst_$m$1.txt && return; done; }
one "" & one _back --turn 180,150,-120 & one _dead --dead & wait
one _attack --clip $A & one _walk --clip $K & one _face --face 90 & wait
W=mm6 one _dark --spot dark; echo SHOTS $m
