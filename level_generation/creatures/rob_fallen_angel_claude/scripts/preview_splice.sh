#!/usr/bin/env bash
# Forearm fix: a review GLB from a body revision (no LODs, no floor fix): reweight_robe -> splice into the base with
# the given maps prefix. Usage: preview_splice.sh <rev> <maps prefix> <out glb>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
rev=$1; maps=$2; out=$3
[[ -f "$here/work/parts_$rev.npz" ]] || cp "$here/work/parts_v1.npz" "$here/work/parts_$rev.npz"
"$G" "$here/scripts/reweight_robe.py" "$here/work/body_$rev.glb" "$here/work/parts_$rev.npz" \
  "$here/work/body_${rev}_rw.glb" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen" | tail -1 | cut -c1-200
"$G" "$here/scripts/splice_fa.py" "$here/work/base/mm7_m150.glb" "$here/work/body_${rev}_rw.glb" "$out" a="$maps" \
  2>&1 | grep -v "Unexpected value\|RuntimeWarning\|frozen" | tail -1 | cut -c1-200
