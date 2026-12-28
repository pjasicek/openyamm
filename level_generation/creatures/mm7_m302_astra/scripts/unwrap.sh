set -eu
S=$(dirname "$0")
P=$(dirname "$S")
mkdir -p "$P/review/stop_b"
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/uv.py" -- "$@" > "$P/review/stop_b/unwrap.txt"
python3 -B "$S/layout.py"
