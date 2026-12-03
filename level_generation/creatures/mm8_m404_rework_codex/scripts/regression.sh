#!/usr/bin/env bash
set -eu
repo=$PWD
p=$PWD/level_generation/creatures/mm8_m404_rework_codex
cd "$p/work/stage"
mkdir -p headless
cd headless
export OPENYAMM_START_MINIMIZED=1
"$repo/build/game/openyamm" --asset-root "$p/work/stage/roots-mounted/candidate" --world mm8 --headless-validate-actor-models > "$p/review/after/validator.log" 2>&1
OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "$repo/build/game/openyamm" --asset-root "$p/work/stage/roots-mounted/candidate" --world mm6 --headless-run-regression-suite actors > "$p/review/after/regression.log" 2>&1
OPENYAMM_REGRESSION_FILTER=mm8_lizardman_warrior_actor_models_keep_tiers_sword_and_native_roles "$repo/build/game/openyamm" --asset-root "$p/work/stage/roots-mounted/candidate" --world mm8 --headless-run-regression-suite actors > "$p/review/after/warrior-regression.log" 2>&1
