set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
bash "$S/private_game.sh"
python3 "$S/game.py" "$@"
