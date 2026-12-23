#!/usr/bin/env bash
# v.sh <out name in review/> <view.py args>: textured view of work/lod0.glb, on the server, here when it is full
D=$(dirname "$(realpath "$0")"); R=$(realpath "$D/.."); export TMPDIR=$R/work/tmp; o=$1; shift; l=$R/work/logs/v_$o.log; g=${GLB:-$R/work/lod0.glb}
"$D/../../opus_wave/server_blender.sh" mm7_m246_opus -- --python "$D/view.py" -- "$g" "$R/review/$o.png" "$@" > "$l" 2>&1; c=$?
[[ $c == 75 ]] && { "$D/../../opus_wave/heavy3.sh" 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$D/view.py" -- "$g" "$R/review/$o.png" "$@" > "$l" 2>&1; c=$?; }
grep "VIEW\|Error" "$l"; exit $c
