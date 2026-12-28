#!/bin/bash
# game.sh "<game.py arguments>" ...: private copy of the game's assets (hard links; changed files are new directory entries), candidate from ready/ inside, one isolated run per argument. OLD=1 keeps the installed model.
set -euo pipefail
P=$(dirname "$(dirname "$(dirname "$(dirname "$(realpath "$0")")")")"); R=$(dirname "$(dirname "$(dirname "$P")")"); G="$P/work/private_game"; export TMPDIR="$P/work/tmp" SDL_AUDIODRIVER=dummy PYTHONDONTWRITEBYTECODE=1 OPENYAMM_START_MINIMIZED=1
if [ -z "${LANE_E:-}" ]; then exec bash "$P/../opus_wave/lane_e.sh" local 6 bash "$P/scripts/claude/tex/game.sh" "$@"; fi
mkdir "$G"; trap 'rm -rf /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/work/private_game' EXIT
mkdir -p "$G/assets/worlds"; cp -p "$R/build/game/openyamm" "$R/settings.ini" "$R/tools/run_game.py" "$G/"; cp -al "$R/assets_dev/engine" "$G/assets/engine"; for w in mm6 mm7 mm8; do cp -al "$R/assets_dev/worlds/$w" "$G/assets/worlds/$w"; done
put() { cp "$1" "$G/fresh"; mv -f "$G/fresh" "$G/assets/$2"; }
if [ -z "${OLD:-}" ]; then
    put "$P/work/actors.yml" worlds/mm7/models/actors.yml; put "$P/${CAND:-next}/mm7_7m452.glb" worlds/mm7/models/mm7_7m452.glb; put "$P/${CAND:-next}/mm7_7m452_billhook_astra.glb" worlds/mm7/models/mm7_7m452_billhook_astra.glb
fi
for a in "$@"; do python3 -B "$P/scripts/claude/tex/game.py" $a; done
