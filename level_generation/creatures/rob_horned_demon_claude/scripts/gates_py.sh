#!/usr/bin/env bash
# Numeric gates without Blender on export/rob_horned_demon.glb (outputs in review/gates/, summary in review/gates/summary.txt):
# arm and hand gate (every clip), collapse, motion audit vs MM9 GEZZAMPT, floor audit, texture quality, reduction UV
# audit, detached parts, winding, bone lengths.
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo=/home/pjasicek/github/OpenYAMM
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; C="$repo/level_generation/creatures/claude_shared"
E="$here/export/rob_horned_demon.glb"; O="$here/review/gates"; mkdir -p "$O" "$here/review/motion"
S="$O/summary.txt"; : > "$S"
NOCLOTH=1 "$G" "$here/scripts/arm_hand_gate.py" "$E" "$O/arm_hand.json" --side L=' L ' --side R=' R ' --outer-only --exact 2>&1 | grep -v Unexpected > "$O/arm_hand.txt"
echo "== arm_hand" >> "$S"; cat "$O/arm_hand.txt" >> "$S"
"$G" "$here/scripts/collapse_gate.py" "$E" "$O/collapse.json" > "$O/collapse.txt" 2>&1
echo "== collapse" >> "$S"; tail -20 "$O/collapse.txt" >> "$S"
"$G" "$C/motion_audit.py" "$E" --out "$here/review/motion" > "$O/motion_audit.txt" 2>&1
echo "== motion vs MM9" >> "$S"; python3 "$here/scripts/motion_cmp.py" "$here/review/motion/rob_horned_demon.json" "$here/review/motion/mm9_gezzampt.json" >> "$S" 2>&1
echo "== floor" >> "$S"; "$G" "$C/floor/floor_audit.py" "$E" 2>&1 | grep -v Unexpected | tail -25 >> "$S"
echo "== texture_quality" >> "$S"; "$G" "$C/texture_quality.py" "$E" 2>&1 | grep -v Unexpected | tail -6 >> "$S"
echo "== detached" >> "$S"; "$G" "$C/detached_parts_audit.py" "$E" --fps 24 2>&1 | grep -v Unexpected | tail -8 >> "$S"
echo "== winding" >> "$S"; "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$E" 2>&1 | tail -2 >> "$S"
echo "== bone lengths" >> "$S"; python3 "$C/bone_length_audit.py" "$E" 2>&1 | tail -3 >> "$S"
echo "== graft seam (F3: both bracers, every clip, hidden stub vertices too; rise_of_baa/scripts/graft_seam_gate.py)" >> "$S"
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/graft_seam_gate.py" "$E" --inner --json "$O/graft_seam.json" 2>&1 \
  | grep -v Unexpected > "$O/graft_seam.txt"
cat "$O/graft_seam.txt" >> "$S"
echo DONE >> "$S"
