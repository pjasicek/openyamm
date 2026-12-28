set -eu
S="$(dirname "$(realpath "$0")")"
bash "$S/private_game.sh"
python3 "$S/first_light.py"
