#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
slot=../../../output/xeen_model_remake/heavyslot.sh
"$slot" 6 scripts/11_game.sh >work/11_game.log 2>&1
"$slot" 4 python3 scripts/13_contracts.py >review/gates/13_contracts.log 2>&1
"$slot" 6 scripts/18_game_lods.sh >work/18_forced_lods.log 2>&1
export TMPDIR="${XDG_RUNTIME_DIR:-/run/user/$(id -u)}"
"$slot" 4 python3 ../../../tools/run_creature_review.py --project "$PWD" check > review/gates/11_viewer.json 2>&1
"$slot" 4 node scripts/12_shots.mjs >work/12_shots.log 2>&1
python3 scripts/15_proofs.py
python3 scripts/15_native.py
"$slot" 6 scripts/13_validations.sh >work/13_validations.log 2>&1
