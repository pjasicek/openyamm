set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
bash "$S/confirm.sh"
python3 "$S/freeze.py" --freeze
python3 "$S/tiers.py" > "$S/../work/colors.log"
bash "$S/paint.sh" Head Body Gear
