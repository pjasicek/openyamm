#!/usr/bin/env bash
# The mount switch (lane E, wave 0): a world whose world.yml says `mount: on_request` stays out of a default run. On
# output/kore/E/on_request_root (the no-Kore view of assets_dev plus a stand-in worlds/kore whose manifest needs a
# package nobody has, so the game refuses to start whenever it mounts it):
#   1. the release scenarios pass without --mount-world (the stand-in is never mounted);
#   2. mm6_map_lifecycle with --mount-world kore fails on the missing package (the request mounts it).
#
#   level_generation/projects/web_world2/kore/tests/engine/run_on_request_world.sh [game binary]
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../../.." && pwd)"
GAME="$(realpath "${1:-$REPO/output/kore/bin/openyamm}")"
ROOT="$REPO/output/kore/E/on_request_root"
mkdir -p "$ROOT/worlds/kore/maps"
for name in engine campaigns languages; do
  [ -e "$REPO/assets_dev/$name" ] && ln -sfn "$REPO/assets_dev/$name" "$ROOT/$name"
done
for world in "$REPO"/assets_dev/worlds/*/; do
  world="$(basename "$world")"
  [ "$world" = kore ] || ln -sfn "$REPO/assets_dev/worlds/$world" "$ROOT/worlds/$world"
done
printf 'id: kore\nname: Kore stand-in\nmount: on_request\ndependencies: [engine, kore_missing_package]\n' \
  > "$ROOT/worlds/kore/world.yml"
printf 'stand-in\n' > "$ROOT/worlds/kore/maps/kr_standin.odm"
OUT="$REPO/output/kore/E/on_request_runs"
mkdir -p "$OUT"
SLOT="$REPO/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh"
status=0
while read -r line; do
  [ -n "$line" ] || continue
  name="$(basename "$line" .yml)"
  run="$OUT/$name.$(date +%s)"
  mkdir -p "$run"
  ( cd "$run" && SDL_AUDIODRIVER=dummy "$SLOT" 6 "$GAME" --user-data "$run/user" --asset-root "$ROOT" \
      --headless-run-scenario "$REPO/tests/scenarios/$line" ) > "$run.log" 2>&1
  code=$?
  echo "default run, $name exit $code"
  [ $code -eq 0 ] || status=1
done < "$REPO/tests/scenarios/release/scenarios.txt"
run="$OUT/requested.$(date +%s)"
mkdir -p "$run"
( cd "$run" && SDL_AUDIODRIVER=dummy "$SLOT" 6 "$GAME" --user-data "$run/user" --asset-root "$ROOT" --mount-world kore \
    --headless-run-scenario "$REPO/tests/scenarios/shared_fx/mm6_map_lifecycle.yml" ) > "$run.log" 2>&1
code=$?
if [ $code -ne 0 ] && grep -q "kore_missing_package" "$run.log"; then
  echo "requested run refused the stand-in as expected (exit $code)"
else
  echo "requested run did not mount the stand-in (exit $code): $run.log"
  status=1
fi
exit $status
