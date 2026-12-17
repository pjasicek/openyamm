#!/usr/bin/env bash
# Geometry step: ws_geom.py (Blender: cut hair, quiver, bow string and rattle; fill the openings) -> review renders of
# the base and the cut body (render_views.py). Usage: scripts/geom.sh <rev> [rattle first joint]
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
repo=/home/pjasicek/github/OpenYAMM
tok=99637be3a5b7436b91728608806479cf
rev=$1; shift
run() {
  "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 8 "$repo/tools/run_creature_blender.sh" \
    --token $tok "$@" | sed 's/Blender log: //' | while read -r log; do
      grep -E "DELETE|FILL|LOOSE|BODY|SAVED|RENDERED|Error|Traceback|line [0-9]" "$log" || true; done
}
rel=level_generation/creatures/rob_water_spirit_claude/scripts
if [[ ! -e "$here/review/base/v_v0.png" ]]; then
  run $rel/render_views.py "$here/work/base/mm7_m282.glb" "$here/review/base/v"
fi
run $rel/ws_geom.py "$here/work/base/mm7_m282.glb" "$here/work/geom_$rev.blend" "$here/work/geom_${rev}_preview.glb" "$@"
run $rel/render_views.py "$here/work/geom_${rev}_preview.glb" "$here/review/geom_$rev/v"
ls "$here/review/geom_$rev/"
