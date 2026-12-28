set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
bash "$S/move.sh" > "$D/pose.txt"
bash "$S/verify.sh" --existing &
checks=$!
bash "$S/boards.sh" > "$S/../work/boards.log"
wait "$checks"
