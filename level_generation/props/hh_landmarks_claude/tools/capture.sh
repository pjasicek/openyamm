#!/bin/bash
# Engine screenshot tour of a Hesper map through the K8 mount (minimized, silent, slot 6).
#   tools/capture.sh <tour.yml> [map stem, default hh_k8field.odm] [seconds, default 60]
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
TOUR="$(readlink -f "$1")"
MAP="${2:-hh_k8field.odm}"
SECONDS_="${3:-60}"
cd "$REPO"
# Never run the game while build-hesper is being relinked.
while pgrep -x cmake >/dev/null; do sleep 5; done
SDL_AUDIODRIVER=dummy level_generation/projects/hesper_hive/tools/slot.sh 6 ./tools/run_game.sh --isolated "k8_$(basename "$TOUR" .yml)" \
  --binary build-hesper/game/openyamm --assets output/hesper_hive/root --extra-mount output/hesper_hive/K8/mount \
  --world hesper --map "$MAP" --position 0 0 3000 --yaw-radians 0 --pitch-degrees 0 --warmup 3 --seconds "$SECONDS_" \
  --set debug.screenshot_tour_path="$TOUR"
