#!/usr/bin/env bash
# One engine-native capture tour (kore/tests/engine/tours/<tour>.tour.yml) with a given game binary, HUD off, in an
# isolated minimized run that holds one of Kore's heavy slots (cap 6). Shots land in output/kore/E/captures/<label>/.
#
#   level_generation/projects/web_world2/kore/tests/engine/capture_tour.sh <label> <binary> <world> <map> <tour> \
#       [run_game.py options: --extra-mount <dir>, --mount-world <id>, --set ...]
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../../.." && pwd)"
LABEL="$1"; BINARY="$(realpath "$2")"; WORLD="$3"; MAP="$4"; TOUR="$5"
shift 5
OUT="$REPO/output/kore/E/captures/$LABEL"
mkdir -p "$OUT"
sed "s|@OUT@|$OUT|" "$HERE/tours/$TOUR.tour.yml" > "$OUT/tour.yml"
cd "$REPO" && "$REPO/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh" 6 \
    python3 tools/run_game.py "kore_e_$LABEL" --world "$WORLD" --map "$MAP" --binary "$BINARY" --warmup 4 --seconds 60 \
    --set debug.screenshot_tour_path="$OUT/tour.yml" "$@" > "$OUT/run.log" 2>&1
code=$?
echo "$LABEL exit $code: $(ls "$OUT"/*.png 2>/dev/null | wc -l) shots in $OUT"
exit $code
