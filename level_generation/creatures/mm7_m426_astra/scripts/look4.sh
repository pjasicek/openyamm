#!/usr/bin/env bash
set -eu
p=$(dirname "$(dirname "$(realpath "$0")")")
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1
clips=("$@")
if [[ $# == 0 ]]; then clips=(Standing Walking Jog Attack Cast Hit Death Dead Fidget); fi
for clip in "${clips[@]}"; do
    model="$p/export/mm7_m426_astra.glb"
    if [[ $clip == Dead ]]; then
        "$p/../../../tools/heavy.sh" 4 python3 "$p/scripts/strips.py" supine
        model="$p/work/supine.glb"
    fi
    "$p/../../../tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$p/../claude_shared/look_check.py" -- "$model" \
        "$p/review/s4/look_$clip.png" --size 200 --cols 3 --turns "0,0;50,0;-50,0;0,25;50,-25;-50,-25;50,25;-50,25;0,-25" --clip "$clip" > "$p/work/look_$clip.log" 2>&1
    tail -4 "$p/work/look_$clip.log"
done
