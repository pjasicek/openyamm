#!/usr/bin/env bash
# Scenarios that guard builds and installs without a planet (lane HR, 2026-11-27): since Hesper is in assets_dev, they
# run on output/hesper_hive/no_planet_root, a view of assets_dev without worlds/hesper (symbolic links to its engine,
# campaigns, languages and every other world; assets_dev itself is never changed).
#
#   level_generation/projects/hesper_hive/tests/run_without_hesper.sh [game binary] [scenario.yml ...]
#
# With no scenarios: tests/scenarios/implants_hidden_without_hesper.yml. Logs in output/hesper_hive/no_planet_runs/.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
GAME="$(realpath "${1:-$REPO/build-hesper/game/openyamm}")"
shift || true
[ $# -gt 0 ] || set -- "$REPO/tests/scenarios/implants_hidden_without_hesper.yml"
ROOT="$REPO/output/hesper_hive/no_planet_root"
mkdir -p "$ROOT/worlds"
for name in engine campaigns languages; do
  ln -sfn "$REPO/assets_dev/$name" "$ROOT/$name"
done
for world in "$REPO"/assets_dev/worlds/*/; do
  world="$(basename "$world")"
  [ "$world" = hesper ] || ln -sfn "$REPO/assets_dev/worlds/$world" "$ROOT/worlds/$world"
done
[ ! -e "$ROOT/worlds/hesper" ] || { echo "$ROOT/worlds/hesper must not exist" >&2; exit 2; }
OUT="$REPO/output/hesper_hive/no_planet_runs"
mkdir -p "$OUT"
status=0
for scenario in "$@"; do
  name="$(basename "$scenario" .yml)"
  run="$OUT/$name.$(date +%s)"
  mkdir -p "$run"
  ( cd "$run" && SDL_AUDIODRIVER=dummy "$REPO/level_generation/projects/hesper_hive/tools/slot.sh" 6 "$GAME" \
      --user-data "$run/user" --asset-root "$ROOT" --headless-run-scenario "$(realpath "$scenario")" ) > "$run.log" 2>&1
  code=$?
  echo "$name exit $code"
  [ $code -eq 0 ] || status=1
done
exit $status
