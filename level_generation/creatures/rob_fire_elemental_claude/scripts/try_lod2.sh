#!/usr/bin/env bash
# LOD2 target trials: lods_fe.py with LOD1 3200 and LOD2 <target>, splice into work/lodloop.glb, body rows of the
# reduction UV audit. The chosen LOD npz files are those of the last target given.
# Usage: scripts/try_lod2.sh <lod2 target> [<lod2 target> ...]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
for t in "$@"; do
  log=$("$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 "$repo/tools/run_creature_blender.sh" \
    --token 01a1d8d70ec646c495c233c6f143ae40 level_generation/creatures/rob_fire_elemental_claude/scripts/lods_fe.py \
    "$here/work/uv_v1s.blend" "$here/work/body" 3200 "$t" | sed 's/Blender log: //')
  grep -E "^LOD|rror" "$log"
  python3 "$here/scripts/splice_fe.py" "$here/work/base/mm6_fie1.glb" "$here/work/rig_joints.json" \
    "$here/work/lodloop.glb" "$here/work/uv_v1s.npz" "$here/work/body_lod1.npz" "$here/work/body_lod2.npz" \
    a="$here/textures/rob_a" b="$here/textures/rob_b" c="$here/textures/rob_c" > /dev/null
  "$G" "$repo/level_generation/creatures/claude_shared/reduction_uv_audit.py" "$here/work/lodloop.glb" \
    "$here/work/lodloop.glb" --json "$here/work/lod_audit_$t.json" 2>&1 | grep "LOD[12] Rob_FE" | cut -c1-150
done
