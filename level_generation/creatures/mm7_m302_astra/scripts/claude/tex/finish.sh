#!/usr/bin/env bash
# finish.sh [skipmerge]: painted layers -> maps -> ramps -> the textured GLBs
T=$(dirname "$(realpath "$0")"); set -e
[ "$1" = skipmerge ] || for w in Body Head Club; do python3 -B $T/merge.py $w | cut -c1-200; done
python3 -B $T/compose.py | cut -c1-200
python3 -B $T/ramps.py | cut -c1-200
python3 -B $T/glb.py
