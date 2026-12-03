#!/usr/bin/env bash
set -eu
proj=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$proj/../../.." && pwd)
"$repo/build/game/openyamm" "$@"
"$repo/build/game/openyamm" --asset-root "$proj/work/runtime_root" --world mm7 --headless-run-scenario "$proj/review/walk_revision1/wander.yml" --scenario-no-color >"$proj/review/walk_revision1/wander.log" 2>&1
