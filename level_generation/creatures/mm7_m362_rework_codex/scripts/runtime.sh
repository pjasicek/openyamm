#!/usr/bin/env bash
set -eu
proj=$PWD
repo=$(cd ../../.. && pwd)
root="$proj/work/runtime_root"
exe="$repo/build/game/openyamm"
mkdir -p work/headless
cd work/headless
export OPENYAMM_START_MINIMIZED=1
"$exe" --asset-root "$root" --world mm7 --headless-validate-actor-models >"$proj/review/gates/validator.log" 2>&1
OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "$exe" --asset-root "$root" --world mm6 --headless-run-regression-suite actors >"$proj/review/gates/regression.log" 2>&1
cd "$proj"
grep -q '0 refused' review/gates/validator.log
grep -q '647 descriptors on 185 models, 0 failed' review/gates/regression.log
sha256sum export/mm7_m362.glb >review/gates/runtime-source.sha256
