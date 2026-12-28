set -eu
S="$(dirname "$0")"
/snap/bin/blender -b --factory-startup --threads 6 --python-exit-code 1 -P "$S/freeze.py" -- "$@" >> "$S/../work/tmp/uv.log" 2>&1
