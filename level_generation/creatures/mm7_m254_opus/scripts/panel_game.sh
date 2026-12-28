#!/usr/bin/env bash
# panel_game.sh <runs>: the game pictures for the review panel (HUD and enemy bars off) -> review/ingame/panel_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; g() { LOCAL=1 $P/../opus_wave/wave_heavy.sh h 6 python3 -B $P/scripts/ingame.py $P "$@" 2>&1 | tail -1; }
A="--world mm7 --ids 277,278,279 --cand --clean"
for w in "$@"; do case $w in
 day) g panel_day $A --time 12:00 --metres 2,5,10,20 --place 1500 --turn 0,20,-20;; dungeon) g panel_dungeon $A --spot dark --view 270 --beside 600 --metres 2,5,10,20 --place -600 --turn 0,20,-20;;
 attack) g panel_attack $A --fight;; corpse) g panel_corpse $A --corpse;; corpsedark) g panel_corpsedark $A --spot dark --corpse;; back) g panel_back $A --time 12:00 --metres 2,5 --place 1500 --turn 180,150,210;;  melee) g panel_melee --world mm7 --ids 277 --cand --start 1000 --melee 420;; blow) for s in 90 -90; do g panel_blow$s --world mm7 --ids 277 --cand --clean --time 12:00 --start 1000 --blow 304 --turn=$s --slow .06; done;; esac; done; echo PANELDONE
