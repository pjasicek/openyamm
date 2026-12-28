set -eu
S="$(dirname "$(realpath "$0")")"
export OMP_NUM_THREADS=1
if [ "$S/motion.py" -nt "$S/../export/mm6_natf.glb" ]; then
    bash "$S/move.sh" > "$S/../review/stop_a/pose.txt"
fi
python3 "$S/measure.py"
python3 "$S/proximity.py"
python3 "$S/drape.py"
python3 "$S/roots.py" > "$S/../review/stop_a/roots.txt"
python3 "$S/contact.py" > "$S/../review/stop_a/contact.txt" &
contact=$!
python3 "$S/turn.py" &
turn=$!
python3 "$S/review.py" revision
wait "$turn"
wait "$contact"
