#!/usr/bin/env bash
# Robe weight trial: reweight_robe.py with the given args -> splice -> prepare_actor_glb -> robe_gate.py.
# Usage: scripts/robe_try.sh <tag> [sigma k top full]
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
tag=$1; shift
"$G" "$here/scripts/reweight_robe.py" "$here/work/body_v1.glb" "$here/work/parts_v1.npz" "$here/work/body_v1_$tag.glb" "$@"
"$G" "$here/scripts/splice_fa.py" "$here/work/base/mm7_m150.glb" "$here/work/body_v1_$tag.glb" \
  "$here/work/try_$tag.glb" a="$here/textures/rob_fa" | tail -1 | cut -c1-120
python3 /home/pjasicek/github/OpenYAMM/tools/prepare_actor_glb.py "$here/work/try_$tag.glb" "$here/work/try_${tag}_rt.glb" \
  > /dev/null
"$G" "$here/scripts/robe_gate.py" "$here/work/try_${tag}_rt.glb" "$here/work/parts_v1.npz" "$here/review/robe_strip_$tag.png"
