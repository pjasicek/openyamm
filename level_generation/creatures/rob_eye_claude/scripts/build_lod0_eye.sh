#!/usr/bin/env bash
# Eye LOD0 runtime files (0 credits, no Blender): splice (base clips byte for byte, 40 tentacle joints) for each file,
# tentacle keys per clip, prepare_actor_glb.
#   export/rob_eye_a_runtime_lod0.glb  tier A (no stalks)    export/rob_eye_runtime_lod0.glb  tiers B and C
# Usage: bash scripts/build_lod0_eye.sh <rev>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
rev=$1
mkdir -p "$here/export"
for f in a bc; do
  if [[ $f == a ]]; then e=$here/export/rob_eye_a; args=(mode=a a="$here/textures/rob_eye_a");
  else e=$here/export/rob_eye; args=(mode=bc c="$here/textures/rob_eye_c" b="$here/textures/rob_eye_b.json"); fi
  "$G" "$here/scripts/splice_eye.py" "$here/work/base/mm9_eye.glb" "$here/work/skinned_$rev.glb" \
    "$here/work/splice_${f}_$rev.glb" "${args[@]}" 2>&1 | grep -E "WELD|PRIM|SPLICED"
  "$G" -u "$here/scripts/tentacle_keys.py" "$here/work/splice_${f}_$rev.glb" "${e}_lod0.glb" 2>&1 \
    | grep -E "CLIP Death |WROTE|Error|Trace"
  python3 "$repo/tools/prepare_actor_glb.py" "${e}_lod0.glb" "${e}_runtime_lod0.glb" 2>&1 | tail -1 | cut -c1-200
done
