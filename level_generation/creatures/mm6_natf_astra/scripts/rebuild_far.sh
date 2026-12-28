set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
bash "$S/far.sh" "$@"
python3 "$S/far_check.py"
python3 "$S/lods.py" "$@"
python3 "$S/sheets.py" levels
