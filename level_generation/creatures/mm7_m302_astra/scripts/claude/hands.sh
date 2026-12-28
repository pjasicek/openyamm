#!/usr/bin/env bash
set -eu
S=$(readlink -f "$(dirname "$0")"); export OPENBLAS_NUM_THREADS=2
python3 -B "$S/hands.py"
/snap/bin/blender -b --factory-startup --python-exit-code 1 -P "$S/hands_low.py" -- "${1:-880}" | grep -v "^Blender\|quit"
