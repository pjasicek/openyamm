#!/usr/bin/env bash
# Game shots on the INSTALLED files (HUD off, same places and light): inst_shots.sh <old|new>. Runs of the old model come before the install. new also films Running, Attack and Death with forced LOD1-3.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus; n=inst_$1; export TMPDIR=$P/work/tmp
g() { local r=$1; shift; python3 -B $P/scripts/ingame.py $P ${n}_$r --ids 49,50,51 "$@" 2>&1 | tail -3 | cut -c1-250; grep -h "load failed" $P/review/ingame/${n}_$r/game.log; }
g day --world mm8 & g back --world mm8 --turn 180 & g dark --world mm6 --spot dark --size .75 & wait
g walk --world mm8 --clip Walking & g heads --world mm8 --near & g death --world mm8 --clip Death & wait
A=Attack; [[ $1 == old ]] && A=${2:-Attack}
g attack --world mm8 --clip "$A" & g fight --world mm8 --fight & wait
[[ $1 == new ]] || exit 0
for c in Running Attack Death; do for l in 1 2 3; do g ${c}_lod$l --world mm8 --clip $c --lod $l & done; wait; done
