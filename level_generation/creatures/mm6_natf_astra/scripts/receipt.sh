set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
python3 "$S/receipt.py" > "$S/../review/stop_b/receipt.txt"
