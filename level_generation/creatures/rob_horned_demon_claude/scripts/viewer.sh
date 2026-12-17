#!/usr/bin/env bash
# Review viewer: per-tier GLBs (ramps baked for three.js) + manifest. Usage: scripts/viewer.sh <revision>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
"$G" "$here/scripts/viewer_variants.py" "$here/export/rob_horned_demon.glb" "$1" 2>&1 | grep -v "Unexpected value"
mkdir -p "$here/review/viewer/feedback"
[[ -f "$here/review/viewer/feedback/user_feedback.json" ]] || echo '{}' > "$here/review/viewer/feedback/user_feedback.json"
V="$here/review/viewer"
python3 "$here/scripts/make_viewer_manifest.py" "$1" "hd_a=Horned Demon A (gold, molten orange)=$V/hd_a_$1.glb" \
  "hd_b=Horned Demon B (bronze, crimson fire)=$V/hd_b_$1.glb" "hd_c=Horned Demon C (pale steel, blue fire)=$V/hd_c_$1.glb" | cut -c1-200
