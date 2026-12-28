set -eu
S="$(dirname "$(realpath "$0")")"
export NATF_DIR=ready NATF_REPORT=stop_b
D="$S/../review/stop_b"
python3 "$S/texture_quality.py" "$S"/../ready/*.glb --json "$D/texture_quality.json" > "$D/quality.txt"
bash "$S/test_mesh.sh" &
b=$!
python3 "$S/turn.py" &
t=$!
bash "$S/test.sh" > "$D/gates.txt"
wait "$t"
wait "$b"
bash "$S/confirm.sh"
cp "$S/../work/tmp/look_check.png" "$D/look_check.png"
