#!/usr/bin/env bash
# film.sh <out name> key=value ...: glbfilm.py on the finished GLB -> review/stop_b/<name>.png
P=$(realpath "$(dirname "$0")/.."); export TMPDIR=$P/work/tmp; o=$P/review/${OUT:-stop_b}/$1.png; shift; mkdir -p $P/review/${OUT:-stop_b}
$P/../opus_wave/heavy3.sh 4 /snap/bin/blender --background --gpu-backend opengl --factory-startup --threads 4 --python-exit-code 1 --python $P/scripts/glbfilm.py -- ${GLB:-$P/export/mm7_m226.glb} $o "$@" 2>&1 | grep "SHOT\|frames\|Error\|line"
