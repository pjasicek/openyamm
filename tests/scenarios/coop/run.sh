#!/bin/bash
# Runs the co-op scenarios (this folder) one after another and prints one line each.
#
#   tests/scenarios/coop/run.sh [name pattern ...]      (default: every scenario; "net_mm9_*" "net_solo_*" ...)
#   OPENYAMM_BIN=<game binary> tests/scenarios/coop/run.sh     (default: build/game/openyamm)
#   COOP_LINE="40 10 0" tests/scenarios/coop/run.sh     (delay ms, jitter ms, loss per thousand)
#
# Two games in one process answer each other within the frame, which hides every fault that needs an answer to be
# late (2026-11-28: a guest's recovery frozen by its own changes overtaking the host's answers showed only from
# 60 ms each way). COOP_LINE puts a line of that kind between the games of every two-game scenario that sets none
# itself: a copy of the scenario gets a coop_network step after its coop_guest step. Run the suite both ways before a
# release; "40 10 0" is a good home connection, tools/coop_bad_line/run.sh a bad one with loss.
#
# Each run goes through tools/heavy.sh with its own user data folder, so several sessions can run it at once.
# Output: output/coop_suite/<scenario>.log (output/coop_suite/line/ with COOP_LINE). The exit status is 1 when any
# scenario failed.
set -u
cd "$(dirname "$0")/../../.." || exit 1
BIN=${OPENYAMM_BIN:-$PWD/build/game/openyamm}
OUT="$PWD/output/coop_suite"
LINE=${COOP_LINE:-}
if [ -n "$LINE" ]; then
    read -r DELAY JITTER LOSS <<< "$LINE"
    OUT="$OUT/line"
    mkdir -p "$OUT/scenarios"
fi
mkdir -p "$OUT"
patterns=("$@")
if [ ${#patterns[@]} -eq 0 ]; then
    patterns=("*")
fi
failed=0
count=0
for pattern in "${patterns[@]}"; do
    for scenario in tests/scenarios/coop/$pattern.yml; do
        [ -f "$scenario" ] || continue
        name=$(basename "$scenario" .yml)
        run="$PWD/$scenario"
        if [ -n "$LINE" ] && ! grep -q '^  - coop_network:' "$scenario"; then
            run="$OUT/scenarios/$name.yml"
            sed "s/^  - coop_guest: {}\$/  - coop_guest: {}\n  - coop_network: {delay_ms: ${DELAY:-40}, jitter_ms: ${JITTER:-0}, loss_permille: ${LOSS:-0}}/" \
                "$scenario" > "$run"
        fi
        user_data=$(mktemp -d "$OUT/user_data.XXXXXX")
        SDL_AUDIODRIVER=dummy tools/heavy.sh 6 timeout 900 "$BIN" --user-data "$user_data" \
            --headless-run-scenario "$run" --scenario-no-color > "$OUT/$name.log" 2>&1
        rc=$?
        # Only the folder made above is removed.
        if [[ -n "$user_data" && "$user_data" == "$OUT"/user_data.* ]]; then
            rm -rf -- "$user_data"
        fi
        count=$((count + 1))
        if [ $rc -eq 0 ]; then
            echo "pass  $name"
        else
            failed=$((failed + 1))
            echo "FAIL  $name  $(grep -m1 '^Scenario failure' "$OUT/$name.log" | sed 's/^Scenario failure: [^ ]* //' | cut -c1-200)"
        fi
    done
done
echo "$count co-op scenarios${LINE:+ over a line of $LINE}, $failed failed"
exit $((failed > 0))
