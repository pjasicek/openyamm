#!/usr/bin/env bash
# private_game.sh: a private, hard-linked copy of program, settings, runner, engine data and the worlds MM6 to MM8 in work/private_game (no disk space). Only read there. Delete it by its full path right after use.
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; G=$R/level_generation/creatures/mm7_m214_astra/work/private_game; [[ -e $G ]] && { echo "exists: $G"; exit 0; }
test -n "$LANE_E"
mkdir -p $G/assets/worlds; cp -p $R/build/game/openyamm $R/settings.ini $R/level_generation/creatures/mm7_m214_astra/scripts/run_game.py $G/; cp -al $R/assets_dev/engine $G/assets/engine; for w in mm6 mm7 mm8; do cp -al $R/assets_dev/worlds/$w $G/assets/worlds/$w; done; # Give mutable text and the actor files their own inode.
find "$G/assets" -type f \( -name '*.yml' -o -name '*.lua' -o -name '*.txt' -o -name 'mm7_m214*.glb' \) -print0 |
while IFS= read -r -d '' p; do
    cp -p "$p" "$p.astra"
    mv "$p.astra" "$p"
done
du -sh "$G"
