#!/usr/bin/env bash
# panel_game.sh <runs>: the game pictures for the review panel (HUD and enemy bars off) -> review/ingame/panel_*. Needs work/private_game and work/cand (candidate.sh).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; g() { python3 -B $P/scripts/ingame_panel.py $P "$@" --cand --clean 2>&1 | tail -1; }
I="--ids 154,155,156"; W="--world mm8 $I"; T="--world mm6 --spot dark $I"
for w in "$@"; do case $w in
 day) g panel_day $W --metres 2,5,10,20 --turn 25,0,-25;; dark) g panel_dark $T --metres 2,5,10,20 --place 3000 --turn 25,0,-25;;
 day20) g panel_day20 $W --metres 20 --place 2050 --turn 25,0,-25;;
 back) g panel_back $W --metres 2,5 --turn 180,150,210;; backdark) g panel_backdark $T --metres 2,5 --turn 180,150,210;;
 hair) g hair_day $W --metres 1,2 --turn 180,150,90;; hairb) g hair_day2 $W --metres 1,2 --turn=-90,180,210;;
 face) g panel_face $W --face 160;; facedark) g panel_facedark $T --face 210 --turn=-35,-35,-35;; look) g panel_look $W --look;;
 attack) g panel_attack --world mm8 --ids 154 --melee 420 --slow .18;; fight) g panel_fight $W --fight;; walk) g panel_walk $W --gait walk --from 650;; chase) g panel_chase $W --gait chase;;
 dead) g panel_dead $W --dead --slow .1 --turn=-60,-60,-60;; deaddark) g panel_deaddark $T --dead --slow .35;;
 corpse) g panel_corpse $W --corpse;; corpsedark) g panel_corpsedark $T --corpse;; esac; done; echo PANELDONE
