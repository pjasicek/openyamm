#!/usr/bin/env bash
# Numeric gates without Blender on export/rob_devil.glb (outputs in review/gates/, summary in review/gates/summary.txt):
# arm and hand gate (every clip), collapse, motion audit vs MM9 STAGE1DEMON (mm9_lesserdemon), floor audit, texture
# quality, reduction UV audit, detached parts, winding, bone lengths. (copy of rob_horned_demon_claude gates_py.sh)
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo=/home/pjasicek/github/OpenYAMM
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; C="$repo/level_generation/creatures/claude_shared"
E="$here/export/rob_devil.glb"; M9="$repo/assets_source/worlds/mm9/models/mm9_lesserdemon.glb"
O="$here/review/gates"; mkdir -p "$O" "$here/review/motion"
S="$O/summary.txt"; : > "$S"
NOCLOTH=1 "$G" "$here/scripts/arm_hand_gate.py" "$E" "$O/arm_hand.json" --side L=' L ' --side R=' R ' --outer-only --exact 2>&1 | grep -v Unexpected > "$O/arm_hand.txt"
echo "== arm_hand" >> "$S"; cat "$O/arm_hand.txt" >> "$S"
"$G" "$here/scripts/grip_gate_dv.py" "$E" "${GRIP:-$here/work/grip_v2.json}" "$O/grip.txt" > /dev/null 2>&1
echo "== whip grip (grip_gate_dv.py, every clip at 48 fps)" >> "$S"; cat "$O/grip.txt" >> "$S"
"$G" "$here/scripts/grip_sheet.py" "$E" "$here/review/grip/sheet" --hand "Bip01 R Hand" --prop Whip_Grip \
  --fingers "Bip01 R Thumb,Bip01 R Index,Bip01 R Middle,Bip01 R Ring,Bip01 R Pinky" 2>&1 | grep -v Unexpected > "$O/grip_sheet.txt"
echo "== whip grip, L7 grip_sheet.py (surface sampled; back excess must be 0 mm)" >> "$S"; cat "$O/grip_sheet.txt" >> "$S"
"$G" "$here/scripts/collapse_gate.py" "$E" "$O/collapse.json" > "$O/collapse.txt" 2>&1
echo "== collapse" >> "$S"; tail -20 "$O/collapse.txt" >> "$S"
"$G" "$C/motion_audit.py" "$E" "$M9" --out "$here/review/motion" > "$O/motion_audit.txt" 2>&1
echo "== motion vs MM9" >> "$S"; python3 "$here/scripts/motion_cmp.py" "$here/review/motion/rob_devil.json" "$here/review/motion/mm9_lesserdemon.json" >> "$S" 2>&1
echo "== floor (floor_check.py; floor_audit.py needs an installed binding)" >> "$S"; "$G" "$here/scripts/floor_check.py" "$E" 2>&1 | grep -v Unexpected | tail -25 >> "$S"
echo "== texture_quality" >> "$S"; "$G" "$C/texture_quality.py" "$E" 2>&1 | grep -v Unexpected | tail -6 >> "$S"
echo "== reduction_uv_audit" >> "$S"; "$G" "$C/reduction_uv_audit.py" "$E" "$here/export/rob_devil_runtime_lod0.glb" 2>&1 | grep -v Unexpected | tail -6 >> "$S"
echo "== detached" >> "$S"; "$G" "$C/detached_parts_audit.py" "$E" --fps 24 2>&1 | grep -v Unexpected | tail -8 >> "$S"
echo "== graft seam (F3: both wrists, every clip; rise_of_baa/scripts/graft_seam_gate.py)" >> "$S"
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/graft_seam_gate.py" "$E" --json "$O/graft_seam.json" 2>&1 | grep -v Unexpected > "$O/graft_seam.txt"
cat "$O/graft_seam.txt" >> "$S"
echo "== winding" >> "$S"; "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$E" 2>&1 | tail -2 >> "$S"
echo "== bone lengths" >> "$S"; python3 "$C/bone_length_audit.py" "$E" 2>&1 | tail -3 >> "$S"
echo DONE >> "$S"
