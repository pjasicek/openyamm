#!/usr/bin/env bash
# Hair-lag trials: splice with HAIR_LAG=<lag> (HAIR_Y0 from the environment) into work/twist/ and run the cage check.
# Usage: scripts/try_hair.sh <lag> [<lag> ...]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
mkdir -p "$here/work/twist"
for s in "$@"; do
  HAIR_LAG=$s python3 "$here/scripts/splice_fe.py" "$here/work/base/mm6_fie1.glb" "$here/work/rig_joints.json" \
    "$here/work/twist/hair_${HAIR_BONE:-Spine2}_$s.glb" "$here/work/uv_v1s.npz" "$here/work/body_lod1.npz" "$here/work/body_lod2.npz" \
    a="$here/textures/rob_a" 2>&1 | grep -E "HAIR|Error|rror:" || exit 1
  "$G" "$here/scripts/cage_clear.py" "$here/work/twist/hair_${HAIR_BONE:-Spine2}_$s.glb"
done
