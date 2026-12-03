#!/bin/bash
set -eu
p="$PWD"; repo=$(cd ../../.. && pwd); root="$p/work/roots/after"; bin="$repo/build/game/openyamm"
mkdir -p work/checks
cd work/checks
export OPENYAMM_START_MINIMIZED=1
for w in mm6 xeen; do
  "$bin" --asset-root "$root" --world "$w" --headless-validate-actor-models >"$p/review/logs/validate_$w.log" 2>&1
done
OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "$bin" --asset-root "$root" --world mm6 --headless-run-regression-suite actors >"$p/review/logs/shared_regression.log" 2>&1
mkdir -p "$p/work/xeen_check/tools/xeen"
cp "$repo"/tools/xeen/*.py "$p/work/xeen_check/tools/xeen/"
ln -sfn "$root" "$p/work/xeen_check/assets_dev"
ln -sfn "$repo/util" "$p/work/xeen_check/util"
python3 "$p/work/xeen_check/tools/xeen/build_world.py" --check >"$p/review/logs/xeen_world.log" 2>&1
