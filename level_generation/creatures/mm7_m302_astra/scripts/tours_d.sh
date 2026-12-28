set -eu
S=$(dirname "$0")
P=$(dirname "$S")
R=$P/review/stop_b
bash "$S/game.sh" new line backs > "$P/work/tmp/game_d.txt"
python3 -B "$S/game_plates.py" rows
python3 -B "$S/seal.py" > "$R/seal.txt"
grep 'pictures in' "$P/work/tmp/game_d.txt"
