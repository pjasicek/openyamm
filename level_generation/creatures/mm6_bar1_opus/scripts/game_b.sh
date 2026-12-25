#!/usr/bin/env bash
# game_b.sh <run> [names]: in-game sequences of the candidate from the private copy -> review/ingame/<run>_<name>; old_* is the model of today, m406 the neighbour to judge by
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_bar1_opus; n=$1; shift; L=$P/work/logs
run() { python3 -B $P/scripts/ingame.py $P $n$1 --world mm6 --ids 478,479,480 --cand "${@:2}" > $L/game_$n$1.log 2>&1; echo "$n$1 exit $?"; grep -h "load failed\|refused" $P/review/ingame/$n$1/game.log; }
old() { python3 -B $P/scripts/ingame.py $P old$1 --world mm6 --ids 478,479,480 "${@:2}" > $L/game_old$1.log 2>&1; echo "old$1 exit $?"; }
for k in "$@"; do case $k in
near) run "" & ;; look) run _look --look & ;; attack) run _attack --clip Attack & ;; death) run _death --clip Death & ;; fight) run _fight --fight & ;; back) run _back --turn 180,150,-120 & ;;
lod1) run _lod1 --lod 1 & ;; lod2) run _lod2 --lod 2 & ;; lod3) run _lod3 --lod 3 & ;; corpse) run _corpse --corpse & ;; face) run _face --face 95 & ;; full) run _full --full & ;; fullturn) run _fullturn --full --turn 45,45,45 & ;; fullturn2) run _fullturn2 --full --turn -45,-45,-45 & ;;
old) old "" & ;; oldcorpse) old _corpse --corpse & ;; m406) python3 -B $P/scripts/ingame.py $P m406 --world mm7 --ids 403,404,405 > $L/game_m406.log 2>&1 & ;; esac
[[ $(jobs -r | wc -l) -ge 3 ]] && wait -n; done; wait; echo ALL
