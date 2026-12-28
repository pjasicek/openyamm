#!/usr/bin/env bash
# private_game.sh: a private, hard-linked copy of program, settings, runner, engine data and the worlds MM6 to MM8 in work/private_game (no disk space). Only read there. Delete it by its full path right after use.
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; G=$R/level_generation/creatures/mm6_mer1_astra/work/private_game; [[ -e $G ]] && { echo "exists: $G"; exit 0; }
mkdir -p $G/assets/worlds; cp -p $R/build/game/openyamm $R/settings.ini $R/tools/run_game.py $G/; cp -al $R/assets_dev/engine $G/assets/engine; for w in mm6 mm7 mm8; do cp -al $R/assets_dev/worlds/$w $G/assets/worlds/$w; done; du -sh $G
