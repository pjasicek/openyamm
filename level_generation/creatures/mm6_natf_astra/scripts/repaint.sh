set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
python3 "$S/tiers.py" > "$S/../work/colors.log"
for name in "$@"; do python3 "$S/paint.py" "$name" > "$S/../work/paint_$name.log"; done
python3 "$S/export.py"
python3 "$S/show.py"
