#!/usr/bin/env bash
# Forearm fix: one deflate try -> body_<rev>.glb, preview splice, the cover gate against the unchanged body.
# Usage: forearm_try.sh <rev> [tube_flush args...]
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
rev=$1; shift
"$G" "$here/scripts/tube_flush.py" "$here/work/body_v1.glb" "$here/work/body_$rev.glb" "$@" 2>&1 \
  | grep -E "SIDE|inner|tube:|MOVED|Error|Trace"
bash "$here/scripts/preview_splice.sh" "$rev" "$here/textures/rob_fa" "$here/work/forearm/preview_$rev.glb" | tail -1 \
  | cut -c1-80
timeout 900 "$G" "$here/scripts/arm_cover_gate.py" "$here/work/forearm/preview_$rev.glb" \
  --ref "$here/work/forearm/preview_v1.glb" 2>&1 | grep -v "Warn\|frozen" | tee "$here/work/forearm/cover_$rev.txt"
