#!/usr/bin/env bash
# Lane ES: run Hesper scenarios headless, one after another, each through a Hesper slot (cap 6).
# ES_ROOT=<root> (default the private root output/hesper_hive/ES/proot), ES_GAME=<binary> (default the lane's new
# binary output/hesper_hive/ES/bin/openyamm.new). Logs: output/hesper_hive/ES/runs/
set -uo pipefail
REPO=/home/pjasicek/github/OpenYAMM
OUT=$REPO/output/hesper_hive/ES/runs
mkdir -p "$OUT"
ROOT=$(realpath "${ES_ROOT:-$REPO/output/hesper_hive/ES/proot}")
GAME=$(realpath "${ES_GAME:-$REPO/output/hesper_hive/ES/bin/openyamm.new}")
SAVE="$REPO/output/hesper_hive/review/calibration/r1-play/saves/hh_finished_mm6.oysav"
status=0
for scenario in "$@"; do
  name=$(basename "$(dirname "$scenario")")_$(basename "$scenario" .yml)
  scenario=$(realpath "$scenario")
  run=$OUT/$name.$(date +%s); mkdir -p "$run/user/saves"
  cp "$SAVE" "$run/user/saves/"
  ( cd "$run" && SDL_AUDIODRIVER=dummy "$REPO/level_generation/projects/hesper_hive/tools/slot.sh" 6 \
      timeout 3600 "$GAME" --asset-root "$ROOT" \
      --user-data "$run/user" --headless-run-scenario "$scenario" ) > "$OUT/$name.log" 2>&1
  code=$?
  echo "$name exit $code"
  [ $code -eq 0 ] || status=1
done
exit $status
