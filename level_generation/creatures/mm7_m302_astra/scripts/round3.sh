set -eu
S=$(dirname "$0")
R=$(dirname "$S")/review/stop_a
/snap/bin/blender -b --factory-startup -t 5 --python-exit-code 1 -P "$S/shape.py" > "$R/shape.txt"
bash "$S/recheck.sh" preview
python3 -B "$S/sections.py" > "$R/sections.txt"
python3 -B "$S/measure.py" > "$R/measure.txt"
python3 -B "$S/round2.py" > "$R/round2.txt"
