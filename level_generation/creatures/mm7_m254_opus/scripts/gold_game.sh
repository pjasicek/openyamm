#!/usr/bin/env bash
# gold material test in the private game copy: noon, against the sun, dungeon, and the installed model at the same places
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m254_opus; g() { LOCAL=1 $P/../opus_wave/wave_heavy.sh h 6 python3 -B $P/scripts/ingame.py $P "$@" 2>&1 | tail -3; }
for w in ${@:-noon shade dark}; do case $w in
 noon) g gold_noon --world mm7 --ids 277,278,279 --cand --time 12:00 --turn 0,25,-25;; shade) g gold_shade --world mm7 --ids 277,278,279 --cand --time 17:30 --view 270;; dark) g gold_dark --world mm7 --ids 277,278,279 --cand --spot dark;;
 face) g cand_face --world mm7 --ids 277,278,279 --cand --time 12:00 --face 90 --turn 0,35,-60;; facedark) g cand_facedark --world mm7 --ids 277,278,279 --cand --spot dark --face 90 --turn 0,35,-60;; faceshade) g cand_faceshade --world mm7 --ids 277,278,279 --cand --time 17:30 --view 270 --face 90 --turn 0,35,-60;;
 spnoon) g sprite_noon --world mm7 --ids 277,278,279 --sprites --time 12:00 --turn 0,25,-25;; spshade) g sprite_shade --world mm7 --ids 277,278,279 --sprites --time 17:30 --view 270;; spdark) g sprite_dark --world mm7 --ids 277,278,279 --sprites --spot dark;;
 lod*) g cand_$w --world mm7 --ids 277,278,279 --cand --time 12:00 --lod ${w#lod};; fight) g cand_fight --world mm7 --ids 277,278,279 --cand --fight;; look) g cand_look --world mm7 --ids 277,278,279 --cand --look;; corpse) g cand_corpse --world mm7 --ids 277,278,279 --cand --corpse;;
 dead) g cand_dead --world mm7 --ids 277,278,279 --cand --dead;; walk) g cand_walk --world mm7 --ids 277,278,279 --cand --gait walk;; chase) g cand_chase --world mm7 --ids 277 --cand --gait chase;;
 back) g gold_back --world mm7 --ids 277,278,279 --cand --time 12:00 --turn 180,150,210;; oldnoon) g old_noon --world mm7 --ids 277,278,279 --time 12:00 --turn 0,25,-25;; oldshade) g old_shade --world mm7 --ids 277,278,279 --time 17:30 --view 270;; olddark) g old_dark --world mm7 --ids 277,278,279 --spot dark;; esac; done
