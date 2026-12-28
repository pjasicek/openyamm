set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
bash "$S/repaint.sh" Head Body Gear
bash "$S/far.sh" body
python3 "$S/far_check.py"
python3 "$S/lods.py"
