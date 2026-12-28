set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
for name in "$@"; do
    python3 "$S/bake.py" "$name" > "$S/../work/bake_$name.log"
    python3 "$S/paint.py" "$name" > "$S/../work/paint_$name.log"
done
