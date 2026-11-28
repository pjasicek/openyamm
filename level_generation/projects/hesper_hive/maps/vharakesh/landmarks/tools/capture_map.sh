#!/bin/bash
# Screenshot a group's painting cameras and close-ups on V-O's built Vharakesh in the shared root (ground heights from
# V-O's gen.ground_z), minimized and silent, game slot 6. Extra args go to run_game (e.g. --set video.lightmaps=false).
#   tools/capture_map.sh <group> <round> [run_game args ...]
set -euo pipefail
G="$1"; R="$2"; shift 2
REPO=/home/pjasicek/github/OpenYAMM
HERE="$(cd "$(dirname "$0")/.." && pwd)"
TOUR=$(python3 "$HERE/tools/tour.py" "$G" "map_$R" --map)
N=$(python3 -c "import yaml;print(len(yaml.safe_load(open('$TOUR'))['shots']))")
cd "$REPO"
while pgrep -x cmake >/dev/null; do sleep 5; done
SDL_AUDIODRIVER=dummy "$HERE/tools/vl_heavy.sh" 6 timeout 900 ./tools/run_game.sh --isolated "vlmap_${G}_$R" \
  --binary build-hesper/game/openyamm --assets output/hesper_hive/root \
  --world hesper --map hh_vharakesh.odm --position 0 0 3000 --yaw-radians 0 --pitch-degrees 0 --warmup 3 \
  --seconds $((40 + 6 * N)) --set debug.screenshot_tour_path="$TOUR" "$@"
ls "$REPO/output/hesper_hive/VL/shots/$G/map_$R"
