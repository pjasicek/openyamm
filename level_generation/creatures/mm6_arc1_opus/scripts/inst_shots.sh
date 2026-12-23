#!/usr/bin/env bash
# inst_shots.sh <name>: the installed files in the game, HUD off, from fixed places -> review/ingame/<name>_*. Side views: --clip turns the three tiers 0, 60 and 90 degrees.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_arc1_opus; n=$1; export CAND= DIST=${DIST:-500}
bash $P/scripts/shoot.sh $n day back near strike dead dark grass
CLIP=Walking bash $P/scripts/shoot.sh ${n}_walk attack
