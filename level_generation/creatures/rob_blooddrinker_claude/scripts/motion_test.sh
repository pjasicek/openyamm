#!/usr/bin/env bash
# Motion test splice with placeholder maps: work/motion_test.glb, then the wing floor and intersection probe.
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
mkdir -p "$here/work/placeholder"
"$G" "$here/scripts/placeholder_maps.py" "$here/work/placeholder/body" 170 150 140
"$G" "$here/scripts/placeholder_maps.py" "$here/work/placeholder/wings" 90 60 55
"$G" "$here/scripts/splice_bd.py" "$here/work/base/mm8_m468.glb" "$here/work/skinned_v1.glb" \
  "$here/work/motion_test.glb" "$here/work/placeholder/body" "$here/work/placeholder/wings"
"$G" "$here/scripts/wing_gate.py" "$here/work/motion_test.glb" "$here/review/wing_strip_all.png"
