#!/usr/bin/env bash
set -eu
proj=$PWD
repo=$(cd ../../.. && pwd)
cd work/headless
"$repo/build/game/openyamm" --asset-root "$proj/work/runtime_root" --world xeen --headless-validate-actor-models >"$proj/review/gates/xeen-validator.log" 2>&1
grep -q '0 refused' "$proj/review/gates/xeen-validator.log"
