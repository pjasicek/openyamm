set -eu
S="$(dirname "$0")"
export FINAL=1
bash "$S/game.sh" lod2 lod3 lod1 day faces tomb fight attack dead corpse shadow
python3 "$S/visibility.py"
python3 "$S/folds.py"
bash "$S/boards_final.sh"
python3 "$S/lineup.py"
python3 "$S/receipt.py"
python3 "$S/swatches.py"
python3 "$S/inspect_b2.py" hands far stored test rim
python3 "$S/small_boards.py"
