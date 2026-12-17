#!/usr/bin/env bash
# Attack spread trials: splice with SPREAD_DEG=<deg> into work/twist/ and print the hand gaps around the gather.
# Usage: scripts/try_spread.sh <deg> [<deg> ...]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
mkdir -p "$here/work/twist"
for s in "$@"; do
  SPREAD_DEG=$s python3 "$here/scripts/splice_fe.py" "$here/work/base/mm6_fie1.glb" "$here/work/rig_joints.json" \
    "$here/work/twist/spread_$s.glb" "$here/work/uv_v1s.npz" "$here/work/body_lod1.npz" "$here/work/body_lod2.npz" \
    a="$here/textures/rob_a" 2>&1 | grep SPREAD
  "$G" "$here/scripts/hand_head_gap.py" "$here/work/twist/spread_$s.glb" Attack | sed -n 8,18p
done
