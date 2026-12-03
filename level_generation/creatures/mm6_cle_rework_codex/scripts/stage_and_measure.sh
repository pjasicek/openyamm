#!/usr/bin/env bash
# Run through the shared heavy slot after build.py.
set -euo pipefail
p=$(realpath "$(dirname "$0")/..")
creatures=$(dirname "$p")
if [[ ${1:-} != --finished ]]; then python3 "$p/scripts/finish_materials.py"; fi
python3 "$creatures/mm8_m632_reduce_claude/scripts/compact_glb.py" "$p/export/mm6_cle.glb"
python3 "$p/scripts/review_setup.py"
python3 "$p/scripts/game_root.py"
python3 "$creatures/claude_shared/motion_audit.py" "$p/export/mm6_cle.glb" --out "$p/work/checks/motion_final"
python3 "$creatures/claude_shared/texture_quality.py" "$p/export/mm6_cle.glb" --json "$p/work/checks/texture.json"
python3 "$p/scripts/measure.py"
python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$p/export/mm6_cle.glb" "$p/export/mm6_cle_staff.glb" > "$p/work/checks/winding.log"
