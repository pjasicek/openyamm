#!/usr/bin/env bash
# Checks of export/rob_fire_elemental.glb: shared gates (gates.json) on the base mm6_fie1 and on the export, their
# difference (gates_diff.py from rob_winged_priest_claude), motion audit against the base, texture quality, reduction UV
# audit of the body LODs against LOD0. Usage: scripts/run_checks_fe.sh <rev>
set -uo pipefail
here=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude
repo=/home/pjasicek/github/OpenYAMM
shared=$repo/level_generation/creatures/claude_shared
WP=$repo/level_generation/creatures/rob_winged_priest_claude/scripts
G=$shared/gltf_venv/bin/python
HS=$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh
rev=$1
mkdir -p "$here/review/gates/motion"
if [ ! -f "$here/review/gates/base_fie1/gates.json" ]; then
  "$HS" 16 "$shared/gates/run_gates.sh" "$here/work/base/mm6_fie1.glb" --config "$here/gates.json" \
    --out "$here/review/gates/base_fie1" > "$here/review/gates/base_fie1.log" 2>&1
fi
"$HS" 16 "$shared/gates/run_gates.sh" "$here/export/rob_fire_elemental.glb" --config "$here/gates.json" \
  --out "$here/review/gates/run_$rev" > "$here/review/gates/run_$rev.log" 2>&1
sed -n 3p "$here/review/gates/base_fie1/gates.md"
sed -n 3p "$here/review/gates/run_$rev/gates.md"
python3 "$WP/gates_diff.py" "$here/review/gates/base_fie1/gates.json" "$here/review/gates/run_$rev/gates.json" \
  | grep -v "row fields"
"$G" "$shared/motion_audit.py" "$here/work/base/mm6_fie1.glb" "$here/export/rob_fire_elemental.glb" \
  --out "$here/review/gates/motion" 2>&1 | grep -v "Unexpected\|frozen\|glb$"
python3 "$WP/motion_compare.py" "$here/review/gates/motion/mm6_fie1.json" \
  "$here/review/gates/motion/rob_fire_elemental.json"
"$G" "$shared/texture_quality.py" "$here/export/rob_fire_elemental.glb" --json "$here/review/gates/texture_$rev.json" \
  2>&1 | grep -v "Unexpected\|frozen"
"$G" "$shared/reduction_uv_audit.py" "$here/export/rob_fire_elemental.glb" "$here/export/rob_fire_elemental.glb" \
  --json "$here/review/gates/reduction_uv_audit_$rev.json" 2>&1 | grep "LOD"
# the body alone (strip_flames.py copies): the cage strands count as obstacles in the full run's penetration rows
python3 "$here/scripts/strip_flames.py" "$here/work/base/mm6_fie1.glb" "$here/work/base/mm6_fie1_body.glb"
python3 "$here/scripts/strip_flames.py" "$here/export/rob_fire_elemental.glb" "$here/work/rob_fire_elemental_body.glb"
if [ ! -f "$here/review/gates/base_fie1_body/gates.json" ]; then
  "$HS" 16 "$shared/gates/run_gates.sh" "$here/work/base/mm6_fie1_body.glb" --config "$here/gates.json" \
    --out "$here/review/gates/base_fie1_body" > "$here/review/gates/base_fie1_body.log" 2>&1
fi
"$HS" 16 "$shared/gates/run_gates.sh" "$here/work/rob_fire_elemental_body.glb" --config "$here/gates.json" \
  --out "$here/review/gates/run_${rev}_body" > "$here/review/gates/run_${rev}_body.log" 2>&1
echo "== body only"
sed -n 3p "$here/review/gates/base_fie1_body/gates.md"
sed -n 3p "$here/review/gates/run_${rev}_body/gates.md"
python3 "$WP/gates_diff.py" "$here/review/gates/base_fie1_body/gates.json" "$here/review/gates/run_${rev}_body/gates.json" \
  | grep -v "row fields"
echo "== body inside the flame cage (convex hull), base then export"
"$G" "$here/scripts/cage_clear.py" "$here/work/base/mm6_fie1.glb"
"$G" "$here/scripts/cage_clear.py" "$here/export/rob_fire_elemental.glb" --json "$here/review/gates/cage_clear_$rev.json"
