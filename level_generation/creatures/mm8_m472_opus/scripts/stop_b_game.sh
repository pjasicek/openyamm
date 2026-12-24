#!/usr/bin/env bash
# stop_b_game.sh <run>: every in-game sequence of the candidate -> review/ingame/<run>_*, sheets review/B_ingame_*.png (new above the installed model, whose shots are in review/ingame/before)
set -euo pipefail; P=$(dirname "$(dirname "$(realpath "$0")")"); n=$1
run() { python3 -B $P/scripts/ingame.py $P ${n}$1 --world mm8 --ids 55,56,57 --cand "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/${n}$1/game.log || true; }
run "" & run _look --look & wait; run _attack --clip Attack & run _cast --clip Cast & wait
run _face --face 95 & run _fight --fight & wait; run _back --turn 180,150,-120 & run _dead --dead & wait
run _lod1 --lod 1 & run _lod2 --lod 2 & wait; run _lod3 --lod 3 & run _face2 --lod 2 --face 130 & wait; run _face3 --lod 3 --face 130
python3 -B $P/scripts/game_sheets.py $n
