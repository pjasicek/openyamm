#!/usr/bin/env bash
# One menu input tour (kore/tests/engine/tours/<tour>.tour.yml: clicks and keys on the 1600 by 900 canvas, console
# lines, captures) with a given game binary, in an isolated minimized run at 1600x900 that holds one of Kore's heavy
# slots (cap 6). @NAME@ placeholders in the tour take NAME=value arguments. Shots land in output/kore/E/captures/<label>/.
#
#   level_generation/projects/web_world2/kore/tests/engine/menu_tour.sh <label> <binary> <world> <map> <tour> \
#       [NAME=value ...] [-- run_game.py options: --extra-mount <dir>, --mount-world <id>, --set ...]
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../../.." && pwd)"
LABEL="$1"; BINARY="$(realpath "$2")"; WORLD="$3"; MAP="$4"; TOUR="$5"
shift 5
OUT="$REPO/output/kore/E/captures/$LABEL"
mkdir -p "$OUT"
sed "s|@OUT@|$OUT|" "$HERE/tours/$TOUR.tour.yml" > "$OUT/tour.yml"
while [ $# -gt 0 ] && [ "$1" != "--" ]; do
  sed -i "s|@${1%%=*}@|${1#*=}|g" "$OUT/tour.yml"
  shift
done
[ "${1:-}" = "--" ] && shift
cd "$REPO" && "$REPO/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh" 6 \
    python3 tools/run_game.py "kore_e_$LABEL" --world "$WORLD" --map "$MAP" --binary "$BINARY" --warmup 4 --seconds 60 \
    --set video.resolution=1600x900 --set debug.menu_input_tour_path="$OUT/tour.yml" "$@" > "$OUT/run.log" 2>&1
code=$?
echo "$LABEL exit $code: $(ls "$OUT"/*.png 2>/dev/null | wc -l) shots in $OUT"
exit $code
