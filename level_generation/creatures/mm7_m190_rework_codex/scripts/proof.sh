#!/usr/bin/env bash
# Run in a single 6 GB heavy slot, after iteration.sh.
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
python3 "$p/scripts/stage.py" > "$p/work/stage.log"
python3 "$p/scripts/contracts.py" > "$p/work/contracts.log"
"$p/scripts/browser-review.sh"
"$p/scripts/game.sh"
build/game/openyamm --asset-root "$p/work/runtime_root" --user-data "$p/work/game_validation" --world mm7 --headless-validate-actor-models > "$p/review/metrics/runtime-validation.log" 2>&1
