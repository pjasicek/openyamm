set -eu
S="$(dirname "$0")"
python3 "$S/fit.py"
/snap/bin/blender -b --factory-startup --threads 6 --python-exit-code 1 -P "$S/shape.py"
/snap/bin/blender -b --factory-startup --threads 6 --python-exit-code 1 -P "$S/sculpt.py"
/snap/bin/blender -b --factory-startup --threads 6 --python-exit-code 1 -P "$S/levels.py"
python3 "$S/audition.py"
python3 "$S/grasp.py" > "$S/../review/stopB/grasp.txt"
