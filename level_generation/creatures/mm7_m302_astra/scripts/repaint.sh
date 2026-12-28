set -eu
S=$(dirname "$0")
R=$(dirname "$S")/review/stop_b
export OMP_NUM_THREADS=5
if [ "${1:-}" = bake ]; then
    python3 -B "$S/layout.py" > "$R/layout.txt"
    python3 -B "$S/sculpt.py" > "$R/high.txt"
    /snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/save_sculpt.py" >> "$R/high.txt"
    python3 -B "$S/review.py" high
    python3 -B "$S/bake.py" > "$R/bake.txt"
fi
bash "$S/package.sh" paint
python3 -B "$S/settled.py" > "$R/settled.txt"
python3 -B "$S/space.py" > "$R/spaceB2.txt"
python3 -B "$S/plates.py" repairs
