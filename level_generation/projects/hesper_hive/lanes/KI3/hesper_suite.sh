#!/usr/bin/env bash
# Lane KI3 (copy of lanes/V-Q/hesper_suite.sh): every Hesper headless scenario on KI3_ROOT (default the shared root), one after another inside one 6 GB slot.
#
#   level_generation/projects/hesper_hive/lanes/KI3/hesper_suite.sh [game binary] [scenario.yml ...]
#
# With no scenarios: tests/*.yml (not the arenas, not the campaign route: tests/run_campaign.sh runs that), every
# dungeon playtest and side test, Kreegfall's walk and encounter, Vharakesh's route. Each run gets fresh user data
# with the finished MM6 save in saves/ (the slice route loads it). Logs and summary.txt in output/hesper_hive/KI3/<KI3_SUITE>/.
# Exit 1 when any scenario fails.
set -uo pipefail
REPO=/home/pjasicek/github/OpenYAMM
PROJECT="$REPO/level_generation/projects/hesper_hive"
GAME="$(realpath "${1:-$REPO/build-hesper/game/openyamm}")"
shift || true
if [ $# -gt 0 ]; then
  LIST=("$@")
else
  LIST=()
  for f in "$PROJECT"/tests/*.yml "$PROJECT"/maps/d*/playtest.yml "$PROJECT"/maps/d*/*_test.yml \
           "$PROJECT"/maps/d13/playtest_exit.yml "$PROJECT"/maps/kreegfall/walk.yml \
           "$PROJECT"/maps/kreegfall/encounter.yml "$PROJECT"/maps/vharakesh/route.yml; do
    case "$f" in *.arena.yml|*/campaign_route*.yml) continue ;; esac
    [ -f "$f" ] && LIST+=("$(realpath "$f")")
  done
fi
while pgrep -x cmake >/dev/null; do sleep 5; done
exec "$PROJECT/tools/slot.sh" 6 bash -s -- "$REPO" "$GAME" "$(realpath "${KI3_ROOT:-$REPO/output/hesper_hive/root}")" "${KI3_SUITE:-suite}" "${LIST[@]}" <<'SUITE'
set -uo pipefail
REPO=$1; GAME=$2; ROOT=$3; NAME=$4; shift 4
OUT="$REPO/output/hesper_hive/KI3/$NAME"
SAVE="$REPO/output/hesper_hive/review/calibration/r1-play/saves/hh_finished_mm6.oysav"
mkdir -p "$OUT"
summary="$OUT/summary.txt"
echo "game: $GAME ($(date -Is))" > "$summary"
status=0
for scenario in "$@"; do
  name="$(basename "$(dirname "$scenario")")_$(basename "$scenario" .yml)"
  run="$OUT/$name.$(date +%s)"
  mkdir -p "$run/user/saves"
  cp "$SAVE" "$run/user/saves/"
  ( cd "$run" && SDL_AUDIODRIVER=dummy timeout 3600 "$GAME" --asset-root "$ROOT" \
      --user-data "$run/user" --headless-run-scenario "$scenario" ) > "$OUT/$name.log" 2>&1
  code=$?
  echo "$name exit $code" | tee -a "$summary"
  [ $code -eq 0 ] || status=1
done
echo "failed: $(grep -c -v ' exit 0$' "$summary" | awk '{print $1 - 1}')" | tee -a "$summary"
exit $status
SUITE
