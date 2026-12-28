set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
export NATF_REPORT=stop_b NATF_DIR=ready
D="$S/../review/stop_b"
python3 "$S/palm.py"
python3 "$S/measure.py"
python3 "$S/proximity.py"
python3 "$S/contact.py" > "$D/contact.txt" &
contact=$!
python3 "$S/turn.py"
wait "$contact"
