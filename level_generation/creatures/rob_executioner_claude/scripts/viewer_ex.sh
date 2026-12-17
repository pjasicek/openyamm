#!/usr/bin/env bash
# Review viewer: per-tier GLBs (ramps baked for three.js) + manifest. Usage: scripts/viewer.sh <revision>
set -euo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
# the scythe baked in for three.js (the engine attaches export/rob_executioner_scythe.glb to the node Scythe)
"$G" "$here/scripts/bake_prop_ex.py" "$here/export/rob_executioner.glb" "$here/export/rob_executioner_scythe.glb" Scythe "$here/work/ex_viewer_src.glb" 2>&1 | grep -v "Unexpected value"
"$G" "$here/scripts/viewer_variants.py" "$here/work/ex_viewer_src.glb" "$1" 2>&1 | grep -v "Unexpected value"
mkdir -p "$here/review/viewer/feedback"
[[ -f "$here/review/viewer/feedback/user_feedback.json" ]] || echo '{"findings": []}' > "$here/review/viewer/feedback/user_feedback.json"
V="$here/review/viewer"
python3 "$here/scripts/make_viewer_manifest.py" "$1" "ex_a=Executioner A (667, Maestro xm1024)=$V/ex_a_$1.glb" "ex_b=Executioner B=$V/ex_b_$1.glb" "ex_c=Executioner C=$V/ex_c_$1.glb" | cut -c1-200
