#!/usr/bin/env bash
# Lane V-O: engine screenshot tour of Vharakesh (minimized, silent, slot 6).  capture.sh <out dir> [seconds] [--set k=v ...]
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
OUTDIR="$(readlink -f "$1")"; SECONDS_="${2:-120}"; shift; shift || true
cd "$REPO"
python3 level_generation/projects/hesper_hive/maps/vharakesh/tools/tour.py "$OUTDIR"
while pgrep -x cmake >/dev/null; do sleep 5; done
SDL_AUDIODRIVER=dummy output/hesper_hive/V-O/vo_heavy.sh 6 ./tools/run_game.sh --isolated "vo_tour_$(date +%s)" \
  --binary build-hesper/game/openyamm --assets output/hesper_hive/root --world mm6 --map hh_vharakesh.odm \
  --position -23552 -21504 1700 --yaw-radians 0 --pitch-degrees 0 --warmup 3 --seconds "$SECONDS_" \
  --set debug.immortal=true --set debug.screenshot_tour_path="$REPO/level_generation/projects/hesper_hive/maps/vharakesh/tour.yml" "$@"
