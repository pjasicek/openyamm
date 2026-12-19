#!/usr/bin/env bash
set -eu
p=$(dirname "$(dirname "$(realpath "$0")")")
export TMPDIR="$p/work" PYTHONDONTWRITEBYTECODE=1
clips=("$@")
if [[ $# == 0 ]]; then clips=(Standing Walking Jog Attack Cast Hit Death Dead Fidget); fi
for clip in "${clips[@]}"; do
    model="$p/work/m426_astra_preview.glb"
    if [[ $clip == Dead ]]; then
        "$p/../../../tools/heavy.sh" 4 python3 "$p/scripts/strips.py" supine
        model="$p/work/supine.glb"
    fi
    "$p/../../../tools/heavy.sh" 16 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$p/../claude_shared/look_check.py" -- "$model" \
        "$p/review/s3/look_$clip.png" --size 172 --turns "0,0;60,0;-60,0;60,-20;-60,20;0,30;0,-30;45,-30" --clip "$clip" > "$p/work/look_$clip.log" 2>&1
    tail -4 "$p/work/look_$clip.log"
done
