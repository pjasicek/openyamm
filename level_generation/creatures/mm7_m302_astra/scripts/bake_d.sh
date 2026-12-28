set -eu
S=$(dirname "$0")
R=$(dirname "$S")/review/stop_b
export OMP_NUM_THREADS=5
python3 -B "$S/sculpt.py" > "$R/high.txt"
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/save_sculpt.py" >> "$R/high.txt"
python3 -B "$S/bake.py" > "$R/bake.txt"
cat "$R/bake.txt"
