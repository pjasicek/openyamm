#!/usr/bin/env bash
# Checks of one Water spirit runtime export (a snake body: the shared gates are for legs and are not run): motion audit
# against the base mm7_m282, texture quality, reduction UV audit, the posed mesh's lowest point per clip (base, then
# export) and winding. Usage: bash scripts/run_checks_ws.sh <rev> <tier>
set -euo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_water_spirit_claude
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/claude_shared
rev=$1; t=$2
e=$here/export/rob_water_spirit_$t
mkdir -p "$here/review/gates"
echo "== motion"
"$G" "$S/motion_audit.py" "$here/work/base/mm7_m282.glb" "$e.glb" --out "$here/review/gates/motion_$t" 2>&1 \
  | grep -v "Unexpected\|frozen"
jq -e '(.clips | length == 8) and all(.clips[]; has("error") | not)' "$here/review/gates/motion_$t/rob_water_spirit_$t.json"
python3 "$here/scripts/motion_compare.py" "$here/review/gates/motion_$t/mm7_m282.json" \
  "$here/review/gates/motion_$t/rob_water_spirit_$t.json"
echo "== texture"
"$G" "$S/texture_quality.py" "$e.glb" 2>&1 | grep -v "Unexpected\|frozen"
echo "== reduction uv"
"$G" "$S/reduction_uv_audit.py" "$e.glb" "${e}_runtime_lod0.glb" --json "$here/review/gates/reduction_uv_audit_${rev}_$t.json" \
  2>&1 | grep "LOD"
jq -e 'all(.nodes[]; length == 4) and all(.nodes[][][]; .escaping == 0)' "$here/review/gates/reduction_uv_audit_${rev}_$t.json"
echo "== mesh lows (base, then export)"
"$G" "$here/scripts/mesh_lows.py" "$here/work/base/mm7_m282.glb" 2>&1 | grep -v "Unexpected\|frozen"
"$G" "$here/scripts/mesh_lows.py" "$e.glb" 2>&1 | grep -v "Unexpected\|frozen"
echo "== winding"
"$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$e.glb" | grep 'inverted closed parts: 0$'
