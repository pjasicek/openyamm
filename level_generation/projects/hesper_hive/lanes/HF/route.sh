#!/usr/bin/env bash
# Lane HF: the full campaign route with the Town Portal Web-tab click replaced by a set_pose (the probe copy
# output/hesper_hive/HF/campaign_route_probe.yml; the click misses on the current binary, lanes/HF.md), then the map-2
# route from that run's own map-1 checkpoint. HF_ROOT (default the HF private root). One 6 GB slot each, in turn.
set -uo pipefail
REPO=/home/pjasicek/github/OpenYAMM
PROJECT=$REPO/level_generation/projects/hesper_hive
ROOT=$(realpath "${HF_ROOT:-$REPO/output/hesper_hive/HF/proot}")
OUT=$REPO/output/hesper_hive/HF/routes; mkdir -p "$OUT"
SAVE="$REPO/output/hesper_hive/review/calibration/r1-play/saves/hh_finished_mm6.oysav"
TAG=${HF_TAG:-route}
run() {  # name scenario [checkpoint]
  local dir=$OUT/$1.$(date +%s); mkdir -p "$dir/user/saves"; cp "$SAVE" "$dir/user/saves/"
  [ -n "${3:-}" ] && cp "$3" "$dir/user/saves/"
  ( cd "$dir" && SDL_AUDIODRIVER=dummy timeout 7200 "$PROJECT/tools/slot.sh" 6 "$REPO/build-hesper/game/openyamm" \
      --asset-root "$ROOT" --user-data "$dir/user" --headless-run-scenario "$2" ) > "$dir.log" 2>&1
  local code=$?; echo "$1 exit $code ($dir.log)"; LAST=$dir; return $code
}
run "${TAG}_full" "$REPO/output/hesper_hive/HF/campaign_route_probe.yml"; full=$?
checkpoint=$LAST/user/saves/hh_campaign_map1.oysav
if [ -f "$checkpoint" ]; then run "${TAG}_map2" "$PROJECT/tests/campaign_route.map2.yml" "$checkpoint"; else echo "no checkpoint"; fi
exit $full
