#!/usr/bin/env bash
# Lane GI: one headless scenario on assets_dev in its own user folder (a Hesper slot, tools/heavy.sh cap 6).
# usage: run_scenario.sh <scenario.yml> <label> [binary]   -> output/hesper_hive/GI/ingame/run_<label>/ and .log
set -u
REPO=/home/pjasicek/github/OpenYAMM
scenario=$1 label=$2 bin=${3:-$REPO/build/game/openyamm}
run=$REPO/output/hesper_hive/GI/ingame/run_$label
mkdir -p "$run/user/saves"
( cd "$run" && SDL_AUDIODRIVER=dummy OPENYAMM_SCENARIO_SAVE_DIR="$run/user/saves" \
    "$REPO/level_generation/projects/hesper_hive/tools/slot.sh" 6 timeout 900 "$bin" --user-data "$run/user" \
    --asset-root "$REPO/assets_dev" --headless-run-scenario "$scenario" ) > "$run.log" 2>&1
code=$?
echo "$label exit $code $(grep -m1 -o 'Scenario passed.*\|Scenario failure.*\|Scenario failed.*' "$run.log")"
