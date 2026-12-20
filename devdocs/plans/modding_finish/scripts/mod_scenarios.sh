#!/usr/bin/env bash
# Runs every scenario under tests/scenarios/mods, each under the game-run memory cap. Usage: mod_scenarios.sh
set -u -o pipefail
root=/home/pjasicek/github/OpenYAMM
# One folder per run, so concurrent runs never read each other's logs.
out=/home/pjasicek/github/OpenYAMM/output/modding_finish_checks/mod_scenarios_$(date +%Y%m%d_%H%M%S)_$$
mkdir -p "$out"
echo "scenario logs: $out"
status=0
for scenario in "$root"/tests/scenarios/mods/*.yml; do
    name=$(basename "$scenario" .yml)
    # check_template.yml is the template `oymap mod check --scenario` fills in, not a runnable scenario.
    if [ "$name" = check_template ]; then
        continue
    fi
    # A fresh user data folder per scenario (review S5#8): the run never reads or migrates the working folder's
    # saves/, settings.ini or mods/. Kept beside the log for inspection.
    user_data="$out/user_data/$name"
    mkdir -p "$user_data"
    ( cd "$root" && tools/heavy.sh 6 timeout 300 ./build/game/openyamm --user-data "$user_data" --headless-run-scenario "$scenario" --scenario-no-color > "$out/$name.log" 2>&1 )
    code=$?
    echo "$name exit $code"
    if [ $code -ne 0 ]; then
        status=1
        grep -n -E "FAIL|Mods:|error|refused" "$out/$name.log" | tail -25
    fi
done
exit $status
