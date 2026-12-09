#!/usr/bin/env bash
# Kore absent (lane E, wave 0; after level_generation/projects/hesper_hive/tests/run_without_hesper.sh): the release
# scenarios on output/kore/no_kore_root, a view of assets_dev without worlds/kore (symbolic links to its engine,
# campaigns, languages and every other world; assets_dev itself is never changed). Lane W runs it too.
#
#   level_generation/projects/web_world2/kore/tests/engine/run_without_kore.sh [game binary] [scenario.yml ...]
#
# Game binary: default output/kore/bin/openyamm. Scenarios: default every line of tests/scenarios/release/scenarios.txt.
# Each run holds one of Kore's heavy slots (cap 6 GB). Logs in output/kore/E/no_kore_runs/. Exit 0 when all pass.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/../../../../../.." && pwd)"
GAME="$(realpath "${1:-$REPO/output/kore/bin/openyamm}")"
shift || true
if [ $# -eq 0 ]; then
  while read -r line; do
    [ -n "$line" ] && set -- "$@" "$REPO/tests/scenarios/$line"
  done < "$REPO/tests/scenarios/release/scenarios.txt"
fi
ROOT="$REPO/output/kore/no_kore_root"
mkdir -p "$ROOT/worlds"
for name in engine campaigns languages; do
  [ -e "$REPO/assets_dev/$name" ] && ln -sfn "$REPO/assets_dev/$name" "$ROOT/$name"
done
for world in "$REPO"/assets_dev/worlds/*/; do
  world="$(basename "$world")"
  [ "$world" = kore ] || ln -sfn "$REPO/assets_dev/worlds/$world" "$ROOT/worlds/$world"
done
[ ! -e "$ROOT/worlds/kore" ] || { echo "$ROOT/worlds/kore must not exist" >&2; exit 2; }
OUT="$REPO/output/kore/E/no_kore_runs"
mkdir -p "$OUT"
status=0
for scenario in "$@"; do
  name="$(basename "$scenario" .yml)"
  run="$OUT/$name.$(date +%s)"
  mkdir -p "$run"
  ( cd "$run" && SDL_AUDIODRIVER=dummy "$REPO/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh" 6 \
      "$GAME" --user-data "$run/user" --asset-root "$ROOT" --headless-run-scenario "$(realpath "$scenario")" ) \
      > "$run.log" 2>&1
  code=$?
  echo "$name exit $code"
  [ $code -eq 0 ] || status=1
done
exit $status
