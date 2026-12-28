#!/usr/bin/env bash
# private_game.sh: private copy of program, settings, runner and data (engine, MM6 to MM8) in work/claude/private_game. Big files are hard links to assets_dev (never write into them); .yml, .txt, .lua and the character's own files are real copies.
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; G=$R/level_generation/creatures/mm7_m470_astra/work/claude/private_game; [[ -e $G ]] && { echo "exists: $G"; exit 0; }
mkdir -p "$G/assets/worlds"; cp -p "$R/build/game/openyamm" "$R/settings.ini" "$R/tools/run_game.py" "$G/"; cp -al "$R/assets_dev/engine" "$G/assets/engine"; for w in mm6 mm7 mm8; do cp -al "$R/assets_dev/worlds/$w" "$G/assets/worlds/$w"; done
python3 "$R/level_generation/creatures/mm7_m470_astra/scripts/unlink_text.py"
echo "linked files left among the copies: $(find "$G/assets" -type f \( -name '*.yml' -o -name '*.txt' -o -name '*.lua' \) -links +1 | wc -l)"; df -h "$G" | tail -1
