#!/usr/bin/env bash
# stop_b_game.sh <run> [sheets]: every in-game sequence of the candidate, from the private game copy -> review/ingame/<run>_*, sheets review/stopB/game_*.jpg|png (new above the model of today)
set -euo pipefail; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_natm_opus; n=$1
run() { python3 -B $P/scripts/ingame.py $P ${n}$1 --world mm6 --ids 616,617,618 --cand "${@:2}" 2>&1 | grep "exit" || echo "FAILED $1"; grep -h "load failed" $P/review/ingame/${n}$1/game.log || true; }
old() { python3 -B $P/scripts/ingame.py $P old$1 --world mm6 --ids 616,617,618 "${@:2}" 2>&1 | grep "exit" || echo "FAILED old$1"; }
if [[ ${2:-} != sheets ]]; then
run "" & old "" & wait
run _attack --clip Attack & run _cast --clip Cast & wait
run _face --face 95 & old _face --face 95 & wait
run _look --look & run _fight --fight & wait
run _back --turn 180,150,-120 & old _back --turn 180,150,-120 & wait
run _lod1 --lod 1 & run _lod2 --lod 2 & wait
run _lod3 --lod 3 & run _lod2b --lod 2 --turn 180,150,-120 & wait
run _corpse --corpse & old _corpse --corpse & wait
run _walk2 --clip Walk2 & run _jog --clip Jog & wait
run _sprint --clip Sprint & run _chase --gait chase & wait
fi
python3 -B $P/scripts/game_sheets.py $P $n
