#!/bin/bash
# The test field's screenshot tour (minimized, silent, a Kore heavy slot of 6): output/kore/P/testfield/captures/.
set -euo pipefail
REPO=/home/pjasicek/github/OpenYAMM
HERE="$(cd "$(dirname "$0")" && pwd)"
python3 "$HERE/tour.py" >/dev/null
cd "$REPO"
SDL_AUDIODRIVER=dummy level_generation/props/kr_structures_claude/tools/p_heavy.sh 6 \
  ./tools/run_game.sh --isolated "krp_field_$(date +%H%M%S)" --binary output/kore/bin/openyamm \
  --assets output/kore/root --extra-mount output/kore/P/mount --world kore --map kr_pfield.odm \
  --position -8192 0 3000 --yaw-radians 0 --pitch-degrees 0 --warmup 3 --seconds "${1:-90}" \
  --set debug.screenshot_tour_path=/home/pjasicek/github/OpenYAMM/output/kore/P/testfield/tour.yml
