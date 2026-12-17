#!/usr/bin/env bash
# Review viewer: per-tier GLBs (ramps baked for three.js) + manifest. Usage: scripts/viewer.sh <revision>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
"$G" "$here/scripts/viewer_variants.py" "$here/export/rob_magog.glb" "$1" 2>&1 | grep -v "Unexpected value"
mkdir -p "$here/review/viewer/feedback"
[[ -f "$here/review/viewer/feedback/user_feedback.json" ]] || echo '{"findings": []}' > "$here/review/viewer/feedback/user_feedback.json"
V="$here/review/viewer"
python3 "$here/scripts/make_viewer_manifest.py" "$1" "mg_a=Magog King A (Maestro orange, ivory horns)=$V/mg_a_$1.glb" \
  "mg_b=Magog King B (burnt red-orange)=$V/mg_b_$1.glb" "mg_c=Magog King C (amber gold)=$V/mg_c_$1.glb" | cut -c1-200
