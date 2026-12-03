#!/usr/bin/env bash
# The isolated runner supplies a private cwd, settings and prepared save. Preserve its scenario contract.
set -eu
proj=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$proj/../../.." && pwd)
exe="$repo/build/game/openyamm"
"$exe" "$@"
"$exe" --asset-root "$proj/work/runtime_root" --world mm7 --headless-validate-actor-models >"$proj/review/gates/mm7_actor_validation.log" 2>&1
"$exe" --asset-root "$proj/work/runtime_root" --world xeen --headless-validate-actor-models >"$proj/review/gates/xeen_actor_validation.log" 2>&1
OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "$exe" --asset-root "$proj/work/runtime_root" --world mm6 --headless-run-regression-suite actors >"$proj/review/gates/every_binding.log" 2>&1

"$exe" --asset-root "$proj/work/runtime_root" --world mm7 --headless-run-scenario "$proj/review/walk/wander.yml" --scenario-no-color >"$proj/review/walk/wander.log" 2>&1
rg -q 'main=Walk2 speed=140' "$proj/review/walk/wander.log"
