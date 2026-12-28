set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_b"
python3 "$S/payload.py" > "$D/input.txt"
if [ "$#" -gt 0 ]; then bash "$S/repaint.sh" "$@"; fi
python3 "$S/lods.py" body
python3 "$S/payload.py" > "$D/output.txt"
diff <(head -1 "$D/input.txt") <(head -1 "$D/output.txt")
bash "$S/receipt.sh"
python3 "$S/sheets.py" levels tiers films
python3 "$S/difference.py" > "$D/switch.txt"
