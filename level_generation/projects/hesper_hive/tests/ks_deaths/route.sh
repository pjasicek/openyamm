#!/usr/bin/env bash
# Lane KS: tests/slice_route.yml headless on the Hesper root with build-hesper (slot cap 6), as lane K9's run.sh.
#   tests/ks_deaths/route.sh      log: output/hesper_hive/KS/route/slice_route.log
set -uo pipefail
REPO=/home/pjasicek/github/OpenYAMM
OUT=$REPO/output/hesper_hive/KS/route
run=$OUT/run.$(date +%s); mkdir -p "$run/user/saves"
cp $REPO/output/hesper_hive/review/calibration/r1-play/saves/hh_finished_mm6.oysav "$run/user/saves/"
( cd "$run" && SDL_AUDIODRIVER=dummy timeout 1500 "$REPO/level_generation/projects/hesper_hive/tools/slot.sh" 6 \
    "$REPO/build-hesper/game/openyamm" --asset-root "$REPO/output/hesper_hive/root" --user-data "$run/user" \
    --headless-run-scenario "$REPO/level_generation/projects/hesper_hive/tests/slice_route.yml" ) > "$OUT/slice_route.log" 2>&1
code=$?
echo "slice_route exit $code"
exit $code
