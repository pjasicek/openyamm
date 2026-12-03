#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
args=(--asset-root "$p/work/roots/after" --user-data "$PWD" --world mm6)
if [[ $A10_CHECK == validate ]]; then
    exec "$repo/build/game/openyamm" "${args[@]}" --headless-validate-actor-models
fi
export OPENYAMM_REGRESSION_FILTER="$A10_CHECK"
exec "$repo/build/game/openyamm" "${args[@]}" --headless-run-regression-suite actors
