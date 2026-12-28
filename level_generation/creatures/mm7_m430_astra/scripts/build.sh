set -eu
S="$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$S/shape.py"
bash "$S/recheck.sh"
