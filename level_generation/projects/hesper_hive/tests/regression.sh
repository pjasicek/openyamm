#!/usr/bin/env bash
# MM6-MM9 and Xeen start and play the same with and without Hesper (lane W, PLAN.md section 1 "no regression").
#
#   level_generation/projects/hesper_hive/tests/regression.sh [game binary]
#
# Runs each world's smoke scenario twice, once on assets_dev (no Hesper) and once on the Hesper root
# (output/hesper_hive/root), one after the other inside one 6 GB heavy slot. Logs and the summary go to
# output/hesper_hive/W/regression/. Exit 1 when any run fails or a run passes on one root and not the other.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
GAME="${1:-$REPO/build-hesper/game/openyamm}"
[ -x "$GAME" ] || GAME="$REPO/build/game/openyamm"
exec "$REPO/level_generation/projects/hesper_hive/tools/slot.sh" 6 bash -s -- "$REPO" "$(realpath "$GAME")" <<'RUN_MATRIX'
set -uo pipefail
REPO=$1
GAME=$2
OUT="$REPO/output/hesper_hive/W/regression"
mkdir -p "$OUT"
SCENARIOS=(
  tests/scenarios/shared_fx/mm6_map_lifecycle.yml
  tests/scenarios/worlds/mm7_roundtrip.yml
  tests/scenarios/worlds/mm8_roundtrip.yml
  tests/scenarios/worlds/mm9_roundtrip.yml
  tests/scenarios/xeen/edge_spans.yml
  tests/scenarios/release/save_load_roundtrip.yml
)
ROOTS=("assets_dev:$REPO/assets_dev" "hesper:$REPO/output/hesper_hive/root")
status=0
summary="$OUT/summary.txt"
echo "game: $GAME ($(date -Is))" > "$summary"
for scenario in "${SCENARIOS[@]}"; do
  results=()
  for entry in "${ROOTS[@]}"; do
    name="${entry%%:*}"; root="${entry#*:}"
    log="$OUT/$(basename "$scenario" .yml).$name.log"
    run="$OUT/run_$name"
    mkdir -p "$run"
    ( cd "$run" && SDL_AUDIODRIVER=dummy "$GAME" --asset-root "$root" \
        --user-data "$run/user" --headless-run-scenario "$REPO/$scenario" ) > "$log" 2>&1
    code=$?
    results+=("$name=$code")
    echo "$scenario $name exit $code" >> "$summary"
    [ $code -eq 0 ] || status=1
  done
  if [ "${results[0]#*=}" != "${results[1]#*=}" ]; then
    echo "  DIFFERS: ${results[*]}" >> "$summary"
    status=1
  fi
done
cat "$summary"
exit $status
RUN_MATRIX
