#!/usr/bin/env bash
# Lane E's W-9 fixture deck: build this Studio project with the published oymap, bake it with tools/lighting/
# bake_outdoor.py (a scratch root of links to assets_dev with the deck in MM8's maps; nothing in assets_dev changes),
# assemble the test mount output/kore/E/W-9/deck/mount (the deck in MM8's maps, its map_stats row 9990 and MM8's
# world.yml with the row's contribution), then run kore/tests/engine/w9_deck.yml on the published game.
#   level_generation/projects/web_world2/kore/tests/engine/w9_deck/make_mount.sh [--no-bake]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../../../.." && pwd)"
SLOT="$REPO/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh"
DK="$REPO/output/kore/E/W-9/deck"
mkdir -p "$DK/build" "$DK/bake" "$DK/root/worlds/mm8/maps" "$DK/root/worlds/mm8/events/maps" \
  "$DK/mount/worlds/mm8/maps" "$DK/mount/worlds/mm8/events/maps" "$DK/mount/worlds/mm8/data_tables"
"$SLOT" 8 "$REPO/output/kore/bin/oymap" build "$HERE" --out "$DK/build" --assets "$REPO/assets_dev"
if [ "${1:-}" != --no-bake ]; then
  ln -sfn "$REPO/assets_source" "$DK/assets_source"
  ln -sfn "$REPO/assets_dev/engine" "$DK/root/engine"
  for child in "$REPO"/assets_dev/worlds/mm8/*; do
    name="$(basename "$child")"
    [ "$name" = maps ] || [ "$name" = events ] || ln -sfn "$child" "$DK/root/worlds/mm8/$name"
  done
  cp "$DK/build/kw9_deck.odm" "$DK/build/kw9_deck.scene.yml" "$DK/root/worlds/mm8/maps/"
  cp "$DK/build/kw9_deck.lua" "$DK/root/worlds/mm8/events/maps/"
  cp "$HERE/profile.json" "$DK/profile.json"
  "$SLOT" 12 blender --background --factory-startup --python-exit-code 1 --python \
    "$REPO/tools/lighting/bake_outdoor.py" -- --profile "$DK/profile.json" --output "$DK/bake" --assets "$DK/root" \
    > "$DK/bake/blender.log" 2>&1
fi
cp "$DK/build/kw9_deck.odm" "$DK/build/kw9_deck.scene.yml" "$DK/bake/kw9_deck.lighting" "$DK/bake/kw9_deck.landshade" \
  "$DK/bake/kw9_deck.bake.json" "$DK/mount/worlds/mm8/maps/"
cp "$DK/build/kw9_deck.lua" "$DK/mount/worlds/mm8/events/maps/"
cp "$HERE/map_stats.txt" "$DK/mount/worlds/mm8/data_tables/map_stats.txt"
{ cat "$REPO/assets_dev/worlds/mm8/world.yml"
  printf '\n# Lane E W-9 fixture deck (test mount only): its map_stats row.\nidRanges:\n  maps: {begin: 9990, end: 9990}\n'
  printf 'tableContributions:\n  - {table: map_stats, idDomain: maps, mode: append, path: data_tables/map_stats.txt}\n'
} > "$DK/mount/worlds/mm8/world.yml"
run="$DK/run.$(date +%s)"
mkdir -p "$run"
( cd "$run" && SDL_AUDIODRIVER=dummy "$SLOT" 6 "$REPO/output/kore/bin/openyamm" --user-data "$run/user" \
    --extra-mount "$DK/mount" --headless-run-scenario "$HERE/../w9_deck.yml" --scenario-no-color ) > "$run.log" 2>&1
code=$?
echo "w9_deck exit $code ($run.log)"
exit $code
