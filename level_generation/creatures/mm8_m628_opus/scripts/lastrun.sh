#!/usr/bin/env bash
# lastrun.sh: solve Hit and Attack, final skeletons, export with all three texture sets, then rounds and attack film
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus
bash $P/scripts/solve_all.sh Hit Attack; bash $P/scripts/paint.sh compose; touch $P/work/tmp/exported
bash $P/scripts/private_game.sh; bash $P/scripts/cand_rounds.sh "face8 --cand --face 100 --lift 0.44" "day7 --cand" "corpse7 --cand --corpse" "dark7 --cand --spot dark --world mm6" "back7 --cand --turn 180,120,-120" "shot7 --cand --shot 420 --slow 0.12"
