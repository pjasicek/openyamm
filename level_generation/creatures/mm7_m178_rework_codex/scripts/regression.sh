set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
mkdir -p "$p/work/headless"
cd "$p/work/headless"
export OPENYAMM_START_MINIMIZED=1
root="$p/work/stage/roots/after"
"$repo/build/game/openyamm" --asset-root "$root" --world mm7 --headless-validate-actor-models > "$p/review/after/validator.log" 2>&1
OPENYAMM_REGRESSION_FILTER=mm6_mm7_mm8_actor_models_build_every_binding "$repo/build/game/openyamm" --asset-root "$root" --world mm6 --headless-run-regression-suite actors > "$p/review/after/regression.log" 2>&1
