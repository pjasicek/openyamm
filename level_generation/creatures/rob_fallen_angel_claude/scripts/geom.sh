#!/usr/bin/env bash
# Geometry step: build_parts.py (numpy) -> fa_geom.py (Blender: delete under the robe, weld, join robe and hair)
# -> review renders of the static preview (render_views.py).
# Usage: scripts/geom.sh <rev> [build_parts key=value ...]
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
repo=/home/pjasicek/github/OpenYAMM
tok=2b4897b03dec49d4a1909dbc519ef79a
rev=$1; shift
python3 "$here/scripts/build_parts.py" "$here/work/measure/base_regions.npz" "$here/work/measure/robe_master.json" \
  "$here/work/parts_$rev.npz" "$here/review/parts_$rev.png" "$@" | grep -v radius
run() {
  "$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 8 "$repo/tools/run_creature_blender.sh" \
    --token $tok "$@" | sed 's/Blender log: //' | while read -r log; do
      grep -E "DELETE|BODY|JOINED|SAVED|Error|Traceback|line [0-9]" "$log" || true; done
}
run level_generation/creatures/rob_fallen_angel_claude/scripts/fa_geom.py "$here/work/base/mm7_m150.glb" \
  "$here/work/parts_$rev.npz" "$here/work/geom_$rev.blend" "$here/work/geom_${rev}_preview.glb"
run level_generation/creatures/rob_fallen_angel_claude/scripts/render_views.py "$here/work/geom_${rev}_preview.glb" \
  "$here/review/geom_$rev/v"
ls "$here/review/geom_$rev/"
