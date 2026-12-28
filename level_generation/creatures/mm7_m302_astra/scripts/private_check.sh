set -eu
S=$(dirname "$0")
bash "$S/game.sh" old oldline new line backs fight fall melee sleeve ai baa
python3 -B "$S/game_plates.py"
python3 -B "$S/seal.py"
