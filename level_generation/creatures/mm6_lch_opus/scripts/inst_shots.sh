#!/usr/bin/env bash
# inst_shots.sh old|new : the game shots around the install, HUD off. old = the backup mounted over the installed files, new = the installed files as they are. -> review/ingame/inst_old*, inst_new*
P=$(realpath "$(dirname "$0")/.."); m=$1; o=(); [[ $m == old ]] && o=(--old)
one() { for t in 1 2 3; do python3 -B $P/scripts/ingame.py $P inst_$m$1 --world ${W:-mm6} --ids ${I:-568,569,570} "${o[@]}" "${@:2}" 2>&1 | tail -1 | tee $P/work/logs/inst_$m$1.txt; grep -q '^exit 0' $P/work/logs/inst_$m$1.txt && return; done; }
one "" & one _back --back & one _dead --dead & wait
one _hit --strike 200 & one _cast --strike 900 & W=xeen I=11280,11281,11282 one _xeen & wait
one _dark --spot dark; echo SHOTS $m
