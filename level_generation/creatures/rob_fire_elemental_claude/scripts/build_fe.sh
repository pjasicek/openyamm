#!/usr/bin/env bash
# Export: splice (body LODs from work/uv_v1s.npz and work/body_lod{1,2}.npz, tier maps textures/rob_{a,b,c}, per-tier
# cage textures textures/cage_*), runtime normal convention (tools/prepare_actor_glb.py), winding check.
# Usage: scripts/build_fe.sh
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
python3 "$here/scripts/splice_fe.py" "$here/work/base/mm6_fie1.glb" "$here/work/rig_joints.json" \
  "$here/export/rob_fire_elemental_spliced.glb" "$here/work/uv_v1s.npz" "$here/work/body_lod1.npz" \
  "$here/work/body_lod2.npz" a="$here/textures/rob_a" b="$here/textures/rob_b" c="$here/textures/rob_c" \
  cage="$here/textures" | grep -E "TWIST|SPREAD|HAIR LAG.*lod 0|CAGE|SPLICED" | cut -c1-200
python3 "$repo/tools/prepare_actor_glb.py" "$here/export/rob_fire_elemental_spliced.glb" \
  "$here/export/rob_fire_elemental.glb" | tail -1
"$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" \
  "$here/export/rob_fire_elemental.glb" 2>&1 | grep -i winding
