set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
D="$S/../review/stop_b"
for level in 3 2 1 0; do
    python3 "$S/holes.py" "$level" "$S/../ready/mm6_natf.glb" > "$D/holes_$level.txt"
done &
check=$!
if [ $# -eq 0 ]; then python3 "$S/sheets.py" levels films tiers impact; fi
wait "$check"
