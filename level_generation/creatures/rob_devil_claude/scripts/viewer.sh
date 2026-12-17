#!/usr/bin/env bash
# Review viewer: per-tier GLBs (ramps baked for three.js) + manifest. Usage: scripts/viewer.sh <revision>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
"$G" "$here/scripts/viewer_variants.py" "$here/export/rob_devil.glb" "$1" 2>&1 | grep -v "Unexpected value"
mkdir -p "$here/review/viewer/feedback"
[[ -f "$here/review/viewer/feedback/user_feedback.json" ]] || echo '{"findings": []}' > "$here/review/viewer/feedback/user_feedback.json"
V="$here/review/viewer"
python3 "$here/scripts/make_viewer_manifest.py" "$1" "dv_a=Pit Fiend A (Maestro red, orange fire whip)=$V/dv_a_$1.glb" \
  "dv_b=Pit Fiend B (oxblood, crimson fire)=$V/dv_b_$1.glb" "dv_c=Pit Lord C (dark maroon, white-gold fire)=$V/dv_c_$1.glb" | cut -c1-200
