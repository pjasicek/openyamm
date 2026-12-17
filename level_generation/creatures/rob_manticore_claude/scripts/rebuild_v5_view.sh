#!/usr/bin/env bash
# Rebuild candidate v5 (build_v5.sh), then its viewer and sheets (viewer_v5.sh), the hole and winding checks.
set -euo pipefail
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
bash "$M/scripts/build_v5.sh" 2>&1 | grep -v "Unexp\|frozen" | cut -c1-200
"$P" "$M/scripts/wing_holes.py" "$M/export/rob_manticore.glb" 0 1 2 3 2>&1 | grep "^mesh" | cut -c1-120
bash "$M/scripts/viewer_v5.sh" > "$M/work/viewer_v5.log" 2>&1
tail -4 "$M/work/viewer_v5.log" | cut -c1-200
