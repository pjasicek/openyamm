#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
args=(--asset-root "$p/work/stage/roots/after" --user-data "$PWD" --world mm6)
if [[ $A20_CHECK == geometry ]]; then exec "$repo/build/game/openyamm" "${args[@]}" --headless-export-indoor-bake-scene 6d02.blv "$p/work/temple.json"; fi
if [[ $A20_CHECK == validate ]]; then
    exec "$repo/build/game/openyamm" "${args[@]}" --headless-validate-actor-models
fi
export OPENYAMM_REGRESSION_FILTER="$A20_CHECK"
exec "$repo/build/game/openyamm" "${args[@]}" --headless-run-regression-suite actors
