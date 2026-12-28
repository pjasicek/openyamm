#!/usr/bin/env bash
# stop_b_game.sh [name...]: game pictures of the candidate (work/cand/cooked as an extra mount), one run after the other
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus; export LOCAL=1; G="python3 $P/scripts/tex/ingame.py $P"
for n in "$@"; do case $n in
 stand) $G g_stand --world mm8 --ids 37,38,39 --cand;;
 back) $G g_back --world mm8 --ids 37,38,39 --cand --turn 180,120,-120;;
 face) $G g_face --world mm8 --ids 37,38,39 --cand --face 100;;
 look) $G g_look --world mm8 --ids 37,38,39 --cand --look;;
 fight) $G g_fight --world mm8 --ids 37,38,39 --cand --fight;;
 dead) $G g_dead --world mm8 --ids 37,38,39 --cand --dead;;
 corpse) $G g_corpse --world mm8 --ids 37,38,39 --cand --corpse;;
 chase) $G g_chase --world mm8 --ids 37 --cand --gait chase;;
 walk) $G g_walk --world mm8 --ids 37,38,39 --cand --gait walk --slow .5 --from 700;;
 dark) $G g_dark --world mm6 --spot dark --ids 37,38,39 --cand;;
esac 2>&1 | tail -1; done
