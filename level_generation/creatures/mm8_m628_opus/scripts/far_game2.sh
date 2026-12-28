#!/usr/bin/env bash
# far_game2.sh: after far_game.sh: the bodies' shadows on by day (levels forced), a fight and a chase with the levels the game chooses -> review/ingame/farshadow_*, farfight, farchase
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus; g() { n=$1; shift; timeout 560 python3 -B $P/scripts/ingame_far.py $P $n --cand --size 1.3 --world mm6 --ids 172,173,174 "$@" > $P/work/logs/game_$n.log 2>&1; echo "$n: exit $? $(tail -n 1 $P/work/logs/game_$n.log | cut -c1-200)"; }
for l in 0 1 2 3; do g farshadow_$l --lod $l --turn 0,60,180 --dist 345,855,2130 --shadows; done; g farfight --fight --shadows; g farchase --gait chase; echo "all done"
