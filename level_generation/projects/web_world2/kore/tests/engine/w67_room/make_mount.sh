#!/usr/bin/env bash
# Lane E's W-6 / W-7 fixture room: build this Studio project, install it into the test mount
# output/kore/E/W-67/mount (`oymap install --mount`: the map in MM6's maps, its map_stats row), then run
# kore/tests/engine/w67_room.yml on the game. OYMAP and GAME default to the published binaries.
#   level_generation/projects/web_world2/kore/tests/engine/w67_room/make_mount.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../../../.." && pwd)"
SLOT="$REPO/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh"
OYMAP="${OYMAP:-$REPO/output/kore/bin/oymap}"
GAME="${GAME:-$REPO/output/kore/bin/openyamm}"
OUT="$REPO/output/kore/E/W-67"
mkdir -p "$OUT/build" "$OUT/mount"
"$SLOT" 8 "$OYMAP" build "$HERE" --out "$OUT/build" --assets "$REPO/assets_dev"
"$OYMAP" install "$HERE" --mount "$OUT/mount" --assets "$REPO/assets_dev" --build "$OUT/build"
run="$OUT/run.$(date +%s)"
mkdir -p "$run"
code=0
( cd "$run" && SDL_AUDIODRIVER=dummy "$SLOT" 6 "$GAME" --user-data "$run/user" --extra-mount "$OUT/mount" \
    --headless-run-scenario "$HERE/../w67_room.yml" --scenario-no-color ) > "$run.log" 2>&1 || code=$?
echo "w67_room exit $code ($run.log)"
exit $code
