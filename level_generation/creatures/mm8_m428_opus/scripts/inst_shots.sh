#!/usr/bin/env bash
# inst_shots.sh <prefix, old or inst>: the INSTALLED model in the game, HUD off: front, back, face, dark place, forced Attack, death and flight -> review/ingame/<prefix>_*
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus
one() { local n=$1; shift; for k in 1 2 3; do timeout 420 python3 $P/scripts/ingame.py $P $n --world mm8 --ids 22,23,24 "$@" && return; done; echo "FAILED $n"; }
# walk and fall (old_death with --old mounts work/before_install): ingame.py ... <prefix>_walk --clip Walk2, <prefix>_death --clip Death
one $1_near; one $1_back --turn 180,180,180; one $1_look --look; one $1_dark --dark; one $1_attack --clip ${2:-Attack}; one $1_fight --fight; echo SHOTS $1
