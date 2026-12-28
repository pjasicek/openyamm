#!/bin/bash
# Private tree following mm6_natm_opus/private_game.sh. Never write into a hard link.
set -euo pipefail
P=$(dirname "$(dirname "$(realpath "$0")")")
R=$(dirname "$(dirname "$(dirname "$P")")")
G="$P/work/private_game"
export TMPDIR="$P/work/tmp" SDL_AUDIODRIVER=dummy PYTHONDONTWRITEBYTECODE=1 OPENYAMM_START_MINIMIZED=1
if [[ -z "${LANE_E:-}" ]]; then
    exec bash "$P/../opus_wave/lane_e.sh" local 6 bash "$P/scripts/glance.sh"
fi
mkdir "$G"
trap 'rm -rf /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_7m452_astra/work/private_game' EXIT
mkdir -p "$G/assets/worlds"
cp -p "$R/build/game/openyamm" "$R/settings.ini" "$R/tools/run_game.py" "$G/"
cp -al "$R/assets_dev/engine" "$G/assets/engine"
for w in mm6 mm7 mm8; do cp -al "$R/assets_dev/worlds/$w" "$G/assets/worlds/$w"; done
python3 -B "$P/scripts/glance.py"
python3 -B "$G/run_game.py" mm7_7m452_astra_A4 --binary "$G/openyamm" --assets "$G/assets" --settings "$G/settings.ini" \
    --world mm7 --map 7out01.odm --position 12552 900 193 --yaw-radians 1.570796327 --pitch-degrees 0 \
    --set video.vsync=true --set debug.immortal=true --set "debug.screenshot_tour_path=$TMPDIR/tour.yml" --warmup 1 --seconds 65
