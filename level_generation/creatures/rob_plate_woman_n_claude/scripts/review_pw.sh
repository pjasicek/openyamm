#!/usr/bin/env bash
# After a full build of every tier (build_tiers_pw.sh): the review viewer, then per tier the viewer shots and value
# check (shots_pw.sh), every gate (gates_pw.sh, HALF = the handle half length of tiers_pw.env's GRIP) and the
# coordinator's grip audit with its textured close-ups (grip_audit_pw.sh). Usage: scripts/review_pw.sh <tag> [tiers]
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
tag="$1"; tiers="${2:-a b c}"
declare -A HALF=([a]=0.075 [b]=0.078 [c]=0.105)
"$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python" "$here/scripts/viewer_pw.py" "$tag" "$tag" 2>&1 \
  | grep -v Warn | tail -1
for t in $tiers; do
  echo "######## tier $t"
  bash "$here/scripts/shots_pw.sh" "$t" "$tag"
  HALF="${HALF[$t]}" bash "$here/scripts/gates_pw.sh" "$t" "$tag"
  bash "$here/scripts/grip_audit_pw.sh" "$t"
done
echo "review done"
