#!/usr/bin/env bash
# Lane V-Q: the full Hesper campaign headless on the Hesper root (tests/campaign_route.md), one 6 GB heavy slot.
#
#   level_generation/projects/hesper_hive/tests/run_campaign.sh [full|map2] [game binary]
#
#   full  tests/campaign_route.yml from the finished MM6 save (the default)
#   map2  tests/campaign_route.map2.yml from the newest full run's map-1 checkpoint (saves/hh_campaign_map1.oysav)
#
# HESPER_ROOT=<root> runs it on another root (a private snapshot); default output/hesper_hive/root.
# Run dir output/hesper_hive/V-Q/campaign/<mode>.<epoch>/ (user data, saves), log beside it as <mode>.<epoch>.log;
# the newest log is also linked as <mode>.log. Exit code: the scenario's.
set -uo pipefail
REPO="$(cd "$(dirname "$0")/../../../.." && pwd)"
PROJECT="$REPO/level_generation/projects/hesper_hive"
MODE="${1:-full}"
GAME="$(realpath "${2:-$REPO/build-hesper/game/openyamm}")"
OUT="$REPO/output/hesper_hive/V-Q/campaign"
ROOT="$(realpath "${HESPER_ROOT:-$REPO/output/hesper_hive/root}")"
SAVE="$REPO/output/hesper_hive/review/calibration/r1-play/saves/hh_finished_mm6.oysav"
case "$MODE" in
  full) SCENARIO="$PROJECT/tests/campaign_route.yml" ;;
  map2) SCENARIO="$PROJECT/tests/campaign_route.map2.yml" ;;
  *) echo "usage: $0 [full|map2] [game binary]" >&2; exit 2 ;;
esac
[ -x "$GAME" ] || { echo "no game binary at $GAME" >&2; exit 2; }
mkdir -p "$OUT"
RUN="$OUT/$MODE.$(date +%s)"
mkdir -p "$RUN/user/saves"
cp "$SAVE" "$RUN/user/saves/"
if [ "$MODE" = map2 ]; then
  checkpoint="$(ls -t "$OUT"/full.*/user/saves/hh_campaign_map1.oysav 2>/dev/null | head -1)"
  [ -n "$checkpoint" ] || { echo "no map-1 checkpoint: run the full route first" >&2; exit 2; }
  echo "checkpoint: $checkpoint"
  cp "$checkpoint" "$RUN/user/saves/"
fi
LOG="$RUN.log"
echo "campaign $MODE: $SCENARIO, $GAME, root $ROOT, log $LOG"
# Wait for other builds (never pgrep -f: it matches this script's own command line).
while pgrep -x cmake >/dev/null; do sleep 5; done
( cd "$RUN" && SDL_AUDIODRIVER=dummy timeout 7200 "$PROJECT/tools/slot.sh" 6 \
    "$GAME" --asset-root "$ROOT" --user-data "$RUN/user" \
    --headless-run-scenario "$SCENARIO" ) > "$LOG" 2>&1
code=$?
ln -sfn "$LOG" "$OUT/$MODE.log"
tail -3 "$LOG"
echo "campaign $MODE exit $code"
exit $code
