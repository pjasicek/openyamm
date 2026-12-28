set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
for name in "$@"; do
    /snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python "$S/uv.py" -- "$name" > "$S/../work/unwrap_$name.log" 2>&1
    tail -5 "$S/../work/unwrap_$name.log"
done
