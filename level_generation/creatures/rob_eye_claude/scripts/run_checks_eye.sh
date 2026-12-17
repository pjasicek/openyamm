#!/usr/bin/env bash
# Checks of the Eye runtime exports rob_eye_a.glb (tier A, no stalks) and rob_eye.glb (tiers B and C): motion audit
# against the base mm9_eye, texture quality, reduction UV audit, the lowest point per clip and winding. The shared
# gates are humanoid and are not run on this floating eye. Usage: bash scripts/run_checks_eye.sh <rev>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/claude_shared
rev=$1
mkdir -p "$here/review/gates"
motion="$here/review/gates/motion_$rev"
echo "== lows (base)"
"$G" "$here/scripts/base_lows.py" "$here/work/base/mm9_eye.glb" 2>&1 | grep -v "Unexpected\|frozen"
echo "== motion"
"$G" "$S/motion_audit.py" "$here/work/base/mm9_eye.glb" "$here/export/rob_eye_a.glb" "$here/export/rob_eye.glb" \
    --out "$motion"
for stem in rob_eye_a rob_eye; do
  f=$here/export/$stem.glb
  echo "#### $stem"
  jq -e '(.clips | length == 14) and all(.clips[]; has("error") | not)' "$motion/$stem.json"
  echo "== tube ends and clips"
  "$G" "$here/scripts/check_joins.py" "$f"
  echo "== texture"
  "$G" "$S/texture_quality.py" "$f" 2>&1 | grep -v "Unexpected\|frozen"
  echo "== reduction uv"
  "$G" "$S/reduction_uv_audit.py" "$f" "$here/export/${stem}_runtime_lod0.glb" \
    --json "$here/review/gates/reduction_uv_audit_${stem}_$rev.json" 2>&1 | grep "LOD"
  jq -e 'all(.nodes[]; length == 4) and all(.nodes[][][]; .escaping == 0)' \
    "$here/review/gates/reduction_uv_audit_${stem}_$rev.json"
  echo "== lows"
  "$G" "$here/scripts/base_lows.py" "$f" 2>&1 | grep -v "Unexpected\|frozen"
  echo "== winding"
  "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$f" | grep 'inverted closed parts: 0$'
done
