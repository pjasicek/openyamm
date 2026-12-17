#!/usr/bin/env bash
# Imp gates on export/rob_imp.glb (summary in review/gates/summary.txt): arm and hand gate (every clip), collapse,
# motion audit against the donor's own clips (no MM9 body for the Imp), floor audit, texture quality, reduction UV
# audit, detached parts, winding, bone lengths; then run_gates in headless Blender.
set -uo pipefail
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/n; repo=/home/pjasicek/github/OpenYAMM
C="$repo/level_generation/creatures/claude_shared"; G="$C/gltf_venv/bin/python"
E="$n/export/rob_imp.glb"; O="$n/review/gates"; mkdir -p "$O" "$n/review/motion"
S="$O/summary.txt"; : > "$S"
NOCLOTH=1 "$G" "$n/scripts/arm_hand_gate.py" "$E" "$O/arm_hand.json" --side L=' L ' --side R=' R ' --outer-only --exact 2>&1 | grep -v Unexpected > "$O/arm_hand.txt"
echo "== arm_hand" >> "$S"; cat "$O/arm_hand.txt" >> "$S"
"$G" "$n/scripts/collapse_gate.py" "$E" "$O/collapse.json" > "$O/collapse.txt" 2>&1
echo "== collapse" >> "$S"; tail -20 "$O/collapse.txt" >> "$S"
"$G" "$C/motion_audit.py" "$E" "$n/work/donor_roles.glb" --out "$n/review/motion" > "$O/motion_audit.txt" 2>&1
echo "== motion vs donor (LoMM gargoyle on its own body)" >> "$S"
python3 "$n/scripts/motion_cmp.py" "$n/review/motion/rob_imp.json" "$n/review/motion/donor_roles.json" >> "$S" 2>&1
echo "== floor" >> "$S"; "$G" "$n/scripts/floor_check.py" "$E" 2>&1 | grep -v Unexpected > "$O/floor.txt"; cat "$O/floor.txt" >> "$S"
echo "== texture_quality" >> "$S"; "$G" "$C/texture_quality.py" "$E" 2>&1 | grep -v Unexpected | tail -6 >> "$S"
echo "== reduction_uv_audit" >> "$S"; "$G" "$C/reduction_uv_audit.py" "$E" "$E" --json "$O/reduction_uv.json" 2>&1 | grep -v Unexpected | grep "LOD" | cut -c1-150 >> "$S"
echo "== detached" >> "$S"; "$G" "$C/detached_parts_audit.py" "$E" --fps 24 2>&1 | grep -v Unexpected | tail -8 >> "$S"
echo "== winding" >> "$S"; "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$E" 2>&1 | tail -2 >> "$S"
echo "== bone lengths" >> "$S"; python3 "$C/bone_length_audit.py" "$E" 2>&1 | tail -3 >> "$S"
bash "$n/scripts/B.sh" gates_wrap.py "$E" --config "$n/gates.json" --out "$O/run" > "$n/work/rungates.txt" 2>&1
echo "== run_gates" >> "$S"; grep -E "FAIL|PASS|WARN" "$n/work/rungates.txt" | tail -5 >> "$S"
if [[ ! -f "$O/run_donor/gates.md" ]]; then bash "$n/scripts/B.sh" gates_wrap.py "$n/work/donor_roles.glb" --config "$n/gates.json" --out "$O/run_donor" > "$n/work/rungates_donor.txt" 2>&1; fi
echo "== run_gates donor (same config)" >> "$S"; sed -n 3p "$O/run_donor/gates.md" >> "$S"
echo "== run_gates ours" >> "$S"; sed -n 3p "$O/run/gates.md" >> "$S"
echo DONE >> "$S"
