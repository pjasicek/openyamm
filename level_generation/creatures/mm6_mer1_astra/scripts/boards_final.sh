set -eu
S="$(dirname "$0")"
export FINAL=1
python3 "$S/game_boards.py"
python3 "$S/compare_final.py" closeups comparison distances thresholds
python3 "$S/small_boards.py"
