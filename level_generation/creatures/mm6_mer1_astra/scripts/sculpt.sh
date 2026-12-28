set -eu
S="$(dirname "$0")"
/snap/bin/blender -b --factory-startup --threads 6 --python-exit-code 1 -P "$S/sculpt.py"
python3 "$S/detail_view.py"
