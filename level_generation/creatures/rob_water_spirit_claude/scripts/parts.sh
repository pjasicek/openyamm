#!/usr/bin/env bash
# Parts step: ws_parts.py (Blender: crest A, crown and hip fins B, hood C, a fluke per tier on the geom v3 body) ->
# review renders per tier (render_views.py). Usage: scripts/parts.sh <rev>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
repo=/home/pjasicek/github/OpenYAMM
tok=99637be3a5b7436b91728608806479cf
rev=$1
run() {
  "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 8 "$repo/tools/run_creature_blender.sh" \
    --token $tok "$@" | sed 's/Blender log: //' | while read -r log; do
      grep -E "PART|TIER|SAVED|RENDERED|Error|Traceback|line [0-9]" "$log" || true; done
}
rel=level_generation/creatures/rob_water_spirit_claude/scripts
run $rel/ws_parts.py "$here/work/geom_v3.blend" "$here/work/part_outlines.json" "$here/work" "$rev"
for t in a b c; do
  run $rel/render_views.py "$here/work/parts_${rev}_${t}_preview.glb" "$here/review/parts_$rev/$t"
done
ls "$here/review/parts_$rev/"
