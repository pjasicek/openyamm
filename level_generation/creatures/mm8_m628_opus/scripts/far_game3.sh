#!/usr/bin/env bash
# far_game3.sh: LOD0, 2 and 3 at 2130 units (88 px) on the open field of MM6 (the MM8 place has a hill there), standing, aiming, running -> review/ingame/f3*_<level>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; g() { n=$1; l=$2; shift 2; timeout 560 python3 -B $P/scripts/ingame_far.py $P ${n}_$l --cand --size 1.3 --ids 172,173,174 --world mm6 --lod $l --dist 855,2130 "$@" > $P/work/logs/game_${n}_$l.log 2>&1; echo "$n $l: exit $?"; }
one() { for l in $1; do g f3 $l --turn 0,60,180; g f3attack $l --turn 30,330,150 --cand-dir cand_attack; g f3run $l --turn 90,45,200 --cand-dir cand_run; done; }
one "0 3" & one 2 & wait; echo "all done"
