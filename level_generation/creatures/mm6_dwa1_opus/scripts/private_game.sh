#!/usr/bin/env bash
# private_game.sh: a private copy of program, settings, runner, engine data and the worlds MM6 to MM8 (their effects are shared) in work/private_game, so that a test run reads nothing from the shared tree. Only reads there. Delete it by its full path after use.
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; G=$R/level_generation/creatures/mm6_dwa1_opus/work/private_game; [[ -e $G ]] && { echo "exists: $G"; exit 0; }
mkdir -p $G/assets/worlds; cp -p $R/build/game/openyamm $R/settings.ini $R/tools/run_game.py $G/; cp -r --reflink=auto $R/assets_dev/engine $G/assets/engine; cp -r --reflink=auto $R/assets_dev/worlds/mm7 $G/assets/worlds/mm7; for w in mm6 mm8; do cp -r --reflink=auto $R/assets_dev/worlds/$w $G/assets/worlds/$w; done; du -sh $G
