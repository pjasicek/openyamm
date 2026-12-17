#!/usr/bin/env bash
# All candidate gates on one tier of build <tag> (lane brief §4.8; after rob_witch_claude/scripts/gates_all.sh):
# grip audit gate (rise_of_baa/scripts/grip_audit_gate.py, the validated one; on a grip_names.py copy, L/R mirrored
# so its side rule reads her right hand: MM9's raw 'Bip01 L' is her right), arm and hand gate (on the GLB
# with the sword), skirt gate, run_gates (Blender, heavy slot), motion audit, texture quality, reduction UV audit, floor
# and gait. Env HALF: the handle half length (m) for the gates' grip surface.
# Usage: scripts/gates_pw.sh <tier a|b|c> <tag>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
S="$repo/level_generation/creatures/claude_shared"; G="$S/gltf_venv/bin/python"; t="$1"; tag="$2"
name=rob_plate_woman; [[ "$t" != a ]] && name=rob_plate_woman_$t
O="$here/review/gates"; mkdir -p "$O" "$here/review/audit_$t"
F() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|Warning:"; }
echo "== grip audit gate ($name)"
python3 "$here/scripts/grip_names.py" "$here/export/$name.glb" "$here/work/${name}_gripnames.glb" --to-grip | tail -1
"$G" "$repo/level_generation/creatures/rise_of_baa/scripts/grip_audit_gate.py" "$here/work/${name}_gripnames.glb" --side R \
  --prop "$here/export/${name}_sword.glb" --node Sword --json "$O/grip_${t}_$tag.json" > "$O/grip_${t}_$tag.txt" 2>&1
echo "grip exit $?"; tail -3 "$O/grip_${t}_$tag.txt"
echo "== winding"
for f in "$name.glb" "${name}_sword.glb"; do F "$G" "$repo/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$here/export/$f" | tail -1; done
echo "== arm and hand gate"
F "$G" "$here/scripts/arm_hand_gate.py" "$here/work/pw${t}_floor_$tag.glb" "$O/arm_hand_${t}_$tag.json" --side "L= L " --side "R= R " \
  --outer-only --arm-names Clavicle,UpperArm,Forearm,Hand,Finger,Thumb,Index,Middle,Ring,Pinky,Twist,Sword | tail -30
echo "== skirt (cloth) gate"
python3 "$here/scripts/skirt_gate_pw.py" "$here/export/$name.glb" "$t" "$O/skirt_${t}_$tag.json" 2>&1 | grep -v Warn
echo "== run_gates (Blender: through the heavy slot)"
python3 "$here/scripts/make_gates_pw.py" "$t" "${HALF:-0.075}" 2>&1 | grep -v Warn
mkdir -p "$O/run_$t"
"$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 16 bash "$S/gates/run_gates.sh" "$here/export/$name.glb" \
  --config "$here/gates_$t.json" --out "$O/run_$t" > "$here/work/gates_${t}_$tag.log" 2>&1
echo "run_gates exit $?"; head -5 "$O/run_$t/gates.md"
echo "== motion audit"
F "$G" "$S/motion_audit.py" "$here/export/$name.glb" --out "$here/review/audit_$t" > /dev/null
echo "== texture quality"
F "$G" "$S/texture_quality.py" "$here/export/$name.glb" --json "$here/review/texture_quality_${t}_$tag.json" | tail -6
echo "== reduction uv audit"
F "$G" "$S/reduction_uv_audit.py" "$here/export/$name.glb" "$here/export/${name}_lod0.glb" --json "$O/reduction_uv_${t}_$tag.json" | tail -8
echo "== floor and gait"
F "$G" "$here/scripts/floor_gait.py" "$here/export/$name.glb" "$O/floor_gait_${t}_$tag.json"
echo "== done"
