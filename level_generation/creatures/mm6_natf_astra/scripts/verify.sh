set -eu
S="$(dirname "$(realpath "$0")")"
if [ "${1:-}" != --existing ]; then bash "$S/move.sh" > "$S/../review/stop_a/pose.txt"; fi
bash "$S/test_mesh.sh"
bash "$S/test.sh" > "$S/../review/stop_a/gates.txt"
bash "$S/confirm.sh"
