#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
root="$p/work/stage/roots/after"
exe="$repo/build/game/openyamm"
logs="$p/review/logs"
mkdir -p "$p/work/regression"
cd "$p/work/regression"
export OPENYAMM_START_MINIMIZED=1
OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "$exe" --asset-root "$root" --world mm6 \
  --headless-run-regression-suite actors > "$logs/647.log" 2>&1
rg '647 descriptors on 185 models, 0 failed|\[PASS\] mm6_mm7_mm8_actor_models_build_every_binding' "$logs/647.log"
"$exe" --asset-root "$root" --world mm7 --headless-validate-actor-models > "$logs/validate-mm7.log" 2>&1
"$exe" --asset-root "$root" --world mm7 --headless-run-scenario "$repo/tests/scenarios/mm7/shoals_underwater_rules.yml" \
  > "$logs/shoals.log" 2>&1
rg 'Scenario passed:' "$logs/shoals.log"
