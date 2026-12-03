#!/usr/bin/env bash
set -eu
repo=$PWD
p=$PWD/level_generation/creatures/mm6_fgt_rework_codex
cd "$p/work/stage"
mkdir -p headless
cd headless
export OPENYAMM_START_MINIMIZED=1
"$repo/build/game/openyamm" --asset-root "$p/work/stage/roots/candidate" --world mm6 --headless-validate-actor-models > "$p/review/gates/validator.log" 2>&1
OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "$repo/build/game/openyamm" --asset-root "$p/work/stage/roots/candidate" --world mm6 --headless-run-regression-suite actors > "$p/review/gates/regression.log" 2>&1
OPENYAMM_REGRESSION_FILTER=mm6_thug_actor_model_tiers_and_mace "$repo/build/game/openyamm" --asset-root "$p/work/stage/roots/candidate" --world mm6 --headless-run-regression-suite actors > "$p/review/gates/thug-regression.log" 2>&1
