#!/usr/bin/env bash
# Runs one scenario under the game-run memory cap and exits with the game's status. Usage: one_scenario.sh <scenario.yml>
set -u
root=/home/pjasicek/github/OpenYAMM
# One folder per run, so concurrent runs never share a log (review S5#12).
out=/home/pjasicek/github/OpenYAMM/output/modding_finish_checks/one_scenario_$(date +%Y%m%d_%H%M%S)_$$
mkdir -p "$out"
name=$(basename "$1" .yml)
# The scenario by its absolute path, and a fresh user data folder of the run (review S5#8): the game never reads or
# migrates the working folder's saves/, settings.ini or mods/.
scenario=$(realpath "$1")
mkdir -p "$out/user_data"
( cd "$root" && tools/heavy.sh 6 timeout 400 ./build/game/openyamm --user-data "$out/user_data" --headless-run-scenario "$scenario" --scenario-no-color > "$out/$name.log" 2>&1 )
code=$?
echo "$name exit $code (log $out/$name.log)"
grep -n -E "FAIL|Mods:|error|refused|Scenario passed|content mod" "$out/$name.log" | tail -30
exit "$code"
