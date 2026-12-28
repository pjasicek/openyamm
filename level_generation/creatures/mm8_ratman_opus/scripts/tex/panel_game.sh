#!/usr/bin/env bash
# panel_game.sh [name...]: the panel's game pictures of the candidate (work/cand/cooked as an extra mount), one run after the other -> review/ingame/p_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_ratman_opus; export LOCAL=1; G="python3 $P/scripts/tex/ingame.py $P"; I="--ids 37,38,39 --cand"
a=("$@"); [[ ${#a[@]} == 0 ]] && a=(day back dark darkcorpse face fight chase walk dead corpse)
for n in "${a[@]}"; do case $n in
 arm) $G p_arm --world mm8 $I --face 110 --aside 40 --pitch -.62 --turn 40,40,40;;
 day) $G p_day --world mm8 $I --dist --base 1200;;
 back) $G p_back --world mm8 $I --turn 180,120,-120;;
 dark) $G p_dark --world mm6 --spot dark $I --dist --base 1000;;
 darkcorpse) $G p_darkcorpse --world mm6 --spot dark $I --corpse;;
 face) $G p_face --world mm8 $I --face 125 --pitch -.42;;
 fight) $G p_fight --world mm8 $I --fight;;
 attack) $G p_attack --world mm8 --ids 38 --cand --fight;;
 chase) $G p_chase --world mm8 --ids 37 --cand --gait chase;;
 walk) $G p_walk --world mm8 $I --gait walk --slow .5 --from 700;;
 fall) $G p_fall --world mm8 $I --dead --time .12;;
 strike) $G p_strike --world mm8 --ids 38 --cand --fight --time .3;;
 dead) $G p_dead --world mm8 $I --dead;;
 corpse) $G p_corpse --world mm8 $I --corpse;;
esac 2>&1 | tail -1; done; echo PANEL_DONE
