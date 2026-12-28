set -eu
P=$(dirname "$(dirname "$0")")
S=$P/scripts
B=$P/export/mm7_m302.glb
R=$P/review/stop_a
if [ "${1:-}" = shape ]; then
    /snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/shape.py" > "$R/shape.txt"
    shift
    python3 -B "$S/move.py" try
    bash "$S/test.sh" TryA TryB
fi
python3 -B "$S/move.py"
python3 -B "$S/check_glb.py" "$B" > "$R/check.txt"
python3 -B "$S/gait_gate.py" "$B" > "$R/sway.txt"
python3 -B "$S/metrics.py" > "$R/metrics.txt"
python3 -B "$S/scan.py" "$B" > "$R/scan.txt"
python3 -B "$S/draw.py" "$@"
