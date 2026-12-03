#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
for check in validate mm6_mm7_mm8_actor_models_build_every_binding; do
    out="$p/review/game/$check.launcher.log"
    A19_CHECK=$check tools/run_game.sh --isolated "bat19-$check" --menu --assets "$p/work/stage/roots/after" --world mm6 --binary "$p/scripts/regression-entry.sh" --warmup 0 --seconds 0 > "$out" 2>&1 || true
    run=$(sed -n 's/^Isolated run: //p' "$out")
    cp "$run/game.log" "$p/review/game/$check.log"
    if [[ $check == validate ]]; then
        rg -q '0 refused' "$p/review/game/$check.log"
    else
        rg -q 'passed=1 failed=0' "$p/review/game/$check.log"
    fi
done
