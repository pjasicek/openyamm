set -eu
S="$(dirname "$0")"
export FINAL=1
if [ "$#" -gt 0 ]; then
    python3 "$S/compose.py" "$@"
fi
python3 "$S/package.py"
python3 "$S/boards.py" compare
python3 "$S/compare_final.py" comparison
python3 "$S/swatches.py"
python3 "$S/inspect_b2.py" hands far stored
python3 "$S/small_boards.py"
