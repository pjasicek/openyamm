#!/usr/bin/env bash
# far_game.sh: the far levels in the game (work/cand, work/cand_attack, work/cand_running, private copy needed): every forced level at the largest size it is shown at (345 / 855 / 2130 units), by day and in the tomb, two runs at a time -> review/ingame/far*_<level>
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; g() { n=$1; l=$2; shift 2; python3 $P/scripts/ingame.py $P ${n}_$l --cand --world mm6 --ids 628,629,630 --lod $l "$@" > $P/work/tmp/g_${n}_$l.log 2>&1; echo "$n $l: $(tail -n 1 $P/work/tmp/g_${n}_$l.log)"; }
all() { for l in $1; do g far $l --turn 0,60,180 --dist 345,855,2130; g farattack $l --turn 30,330,150 --dist 345,855,2130 --cand-dir cand_attack; g farrun $l --turn 90,45,200 --dist 345,855,2130 --cand-dir cand_running; g fartomb $l --turn 20,340,0 --dist 345,855,2130 --spot dark; done; }
if [[ -n ${LEVELS:-} ]]; then all "$LEVELS"; else all "0 2" & all "1 3" & wait; fi; echo "all done"
