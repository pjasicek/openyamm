#!/usr/bin/env bash
# Checks of the Fallen Angel runtime export: shared gates on the base Angel (once) and on the export, their
# difference, motion audit against the base, texture quality, reduction UV audit, the robe gate on the final file and
# the lowest point per clip. Usage: bash scripts/run_checks_fa.sh <rev>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude
repo=/home/pjasicek/github/OpenYAMM
rel=level_generation/creatures/rob_fallen_angel_claude
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/claude_shared
rev=$1
slot=$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh
if [[ ! -f "$here/review/gates/base/gates.json" ]]; then
  (cd "$repo" && "$slot" 16 level_generation/creatures/claude_shared/gates/run_gates.sh "$rel/work/base/mm7_m150.glb" \
    --config "$rel/gates.json" --out "$rel/review/gates/base" > "$here/work/gates_base.log" 2>&1)
fi
(cd "$repo" && "$slot" 16 level_generation/creatures/claude_shared/gates/run_gates.sh "$rel/export/rob_fallen_angel.glb" \
  --config "$rel/gates.json" --out "$rel/review/gates/run_$rev" > "$here/work/gates_$rev.log" 2>&1)
echo "== gates"
sed -n 3p "$here/review/gates/run_$rev/gates.md"
python3 "$here/scripts/gates_diff.py" "$here/review/gates/base/gates.json" "$here/review/gates/run_$rev/gates.json" \
  | grep -v "row fields"
echo "== motion"
"$G" "$S/motion_audit.py" "$here/work/base/mm7_m150.glb" "$here/export/rob_fallen_angel.glb" \
  --out "$here/review/gates/motion" 2>&1 | grep -v "Unexpected\|frozen\|glb$"
python3 "$here/scripts/motion_compare.py" "$here/review/gates/motion/mm7_m150.json" \
  "$here/review/gates/motion/rob_fallen_angel.json"
echo "== texture"
"$G" "$S/texture_quality.py" "$here/export/rob_fallen_angel.glb" 2>&1 | grep -v "Unexpected\|frozen"
echo "== reduction uv"
"$G" "$S/reduction_uv_audit.py" "$here/export/rob_fallen_angel.glb" "$here/export/rob_fallen_angel_runtime_lod0.glb" \
  --json "$here/review/gates/reduction_uv_audit_$rev.json" 2>&1 | grep "LOD"
echo "== robe"
"$G" "$here/scripts/robe_gate.py" "$here/export/rob_fallen_angel.glb" "$here/work/parts_v1.npz" \
  "$here/review/robe_strip_$rev.png" 2>&1 | grep -v "Unexpected\|frozen"
echo "== lows"
"$G" "$here/scripts/base_lows.py" "$here/export/rob_fallen_angel.glb" 2>&1 | grep -v "Unexpected\|frozen"
