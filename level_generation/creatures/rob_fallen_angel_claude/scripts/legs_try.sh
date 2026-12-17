#!/usr/bin/env bash
# Tries legs_together.py fall shares on the current LOD0: floor fix, then the robe gate on Death.
# Usage: scripts/legs_try.sh <part> [<part> ...]
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
for p in "$@"; do
  "$G" "$here/scripts/legs_together.py" "$here/export/rob_fallen_angel_lod0.glb" "$here/work/legs_$p.glb" "$p" \
    2>&1 | grep -v Unexpected | tail -1 > /dev/null
  python3 "$repo/tools/prepare_actor_glb.py" "$here/work/legs_$p.glb" "$here/work/legs_${p}_rt.glb" > /dev/null 2>&1
  echo "PART $p $(python3 "$repo/level_generation/creatures/claude_shared/floor/floor_fix.py" "$here/work/legs_${p}_rt.glb" \
    "$here/work/legs_${p}_floor.glb" --raise-uniform Walking --ground-death Death Dead 2>&1 | grep Dead:)"
  "$G" "$here/scripts/robe_gate.py" "$here/work/legs_${p}_floor.glb" "$here/work/parts_v1.npz" \
    "$here/review/robe_strip_legs_$p.png" 2>&1 | grep -E "^Death|^Dead "
done
