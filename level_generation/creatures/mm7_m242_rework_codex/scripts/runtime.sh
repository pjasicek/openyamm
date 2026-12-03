#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
job="$p/scripts/job.sh"
met="$p/review/metrics"
"$job" 4 python3 "$p/scripts/stage.py" > "$met/cook.log"
"$job" 6 python3 "$p/scripts/game.py" candidate switch
for version in before candidate; do
    for place in out in; do
        "$job" 6 python3 "$p/scripts/game.py" "$version" "$place"
    done
done
mkdir -p "$p/work/user-data"
root="$p/work/stage/roots/candidate"
(cd "$root" && sha256sum worlds/mm7/models/mm7_m242.glb worlds/mm7/models/actors.yml) > "$met/regression-input.sha256"
exe=("$repo/build/game/openyamm" --asset-root "$p/work/stage/roots/candidate" --user-data "$p/work/user-data")
"$job" 6 "${exe[@]}" --world mm7 --headless-validate-actor-models > "$met/engine-bindings.log" 2>&1
"$job" 6 env OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "${exe[@]}" --world mm6 --headless-run-regression-suite actors > "$met/engine-regression.log" 2>&1
(cd "$root" && sha256sum -c "$met/regression-input.sha256") > "$met/regression-input-check.txt"
