#!/bin/bash
# Screenshot a group's painting cameras on its test field (minimized, silent, game slot 6).
#   tools/capture.sh <group> <round> [name ...]
set -euo pipefail
G="$1"; R="$2"; shift 2
REPO=/home/pjasicek/github/OpenYAMM
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TOUR=$(python3 "$HERE/tools/tour.py" "$G" "$R" "$@")
STEM=$(python3 -c "import sys;sys.path.insert(0,'$HERE/tools');import field;print(field.FIELDS['$G'][1])")
N=$(python3 -c "import yaml;print(len(yaml.safe_load(open('$TOUR'))['shots']))")
cd "$REPO"
while pgrep -x cmake >/dev/null; do sleep 5; done   # never run while build-hesper relinks
SDL_AUDIODRIVER=dummy "$HERE/tools/vl_heavy.sh" 6 timeout 600 ./tools/run_game.sh --isolated "vl_${G}_$R" \
  --binary build-hesper/game/openyamm --assets output/hesper_hive/root --extra-mount "output/hesper_hive/VL/mount_$G" \
  --world hesper --map "$STEM.odm" --position 0 0 3000 --yaw-radians 0 --pitch-degrees 0 --warmup 3 \
  --seconds $((30 + 6 * N)) --set debug.screenshot_tour_path="$TOUR"
ls "$REPO/output/hesper_hive/VL/shots/$G/$R"
