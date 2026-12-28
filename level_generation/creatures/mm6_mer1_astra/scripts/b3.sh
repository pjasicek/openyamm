set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
A="$P/review/stopB3"
export FINAL=1
if [ "$#" -gt 0 ]; then
    python3 "$S/compose.py" "$@"
fi
python3 "$S/package.py"
python3 "$S/check_glb.py" "$P/ready/mm6_mer1.glb" "$P/ready/mm6_mer1_club_astra.glb" > "$A/glb.txt"
python3 "$S/wax_probe.py" > "$A/wax.txt"
python3 "$S/boards.py" compare
python3 "$S/compare_final.py" comparison
python3 "$S/inspect_b2.py" stored > "$A/mouth.txt"
python3 "$S/small_boards.py"
