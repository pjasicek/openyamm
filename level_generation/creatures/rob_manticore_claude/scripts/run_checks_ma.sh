#!/usr/bin/env bash
# Checks of the Manticore runtime export (a quadruped: the shared gates are humanoid and are not run): motion audit
# against the base mm7_m278, texture quality, reduction UV audit, the wing gate on the final file and the lowest point
# per clip. Usage: bash scripts/run_checks_ma.sh <rev>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_manticore_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/claude_shared
rev=$1
mkdir -p "$here/review/gates"
echo "== motion"
"$G" "$S/motion_audit.py" "$here/work/base/mm7_m278.glb" "$here/export/rob_manticore.glb" \
  --out "$here/review/gates/motion" 2>&1 | grep -v "Unexpected\|frozen\|glb$"
python3 "$here/scripts/motion_compare.py" "$here/review/gates/motion/mm7_m278.json" \
  "$here/review/gates/motion/rob_manticore.json"
echo "== texture"
"$G" "$S/texture_quality.py" "$here/export/rob_manticore.glb" 2>&1 | grep -v "Unexpected\|frozen"
echo "== reduction uv"
"$G" "$S/reduction_uv_audit.py" "$here/export/rob_manticore.glb" "$here/export/rob_manticore_runtime_lod0.glb" \
  --json "$here/review/gates/reduction_uv_audit_$rev.json" 2>&1 | grep "LOD"
echo "== lows (base, then export)"
"$G" "$here/scripts/base_lows.py" "$here/work/base/mm7_m278.glb" 2>&1 | grep -v "Unexpected\|frozen"
"$G" "$here/scripts/base_lows.py" "$here/export/rob_manticore.glb" 2>&1 | grep -v "Unexpected\|frozen"
echo "== wings"
"$G" "$here/scripts/wing_gate.py" "$here/export/rob_manticore.glb" "$here/review/wing_strip_final_$rev.png" 2>&1 \
  | grep -v "Unexpected\|frozen" | tail -3
echo "== winding"
"$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$here/export/rob_manticore.glb" \
  | grep WINDING
