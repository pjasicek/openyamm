#!/usr/bin/env bash
# All candidate gates on build <tag> (lane brief §4.8): arm and hand gate (on the GLB with the staff), run_gates,
# motion audit, texture quality, reduction UV audit, floor/gait (model space), LOD counts. Light jobs; no Blender.
# Usage: scripts/gates_all.sh <tag>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
S="$repo/level_generation/creatures/claude_shared"; G="$S/gltf_venv/bin/python"; tag="$1"
O="$here/review/gates"; mkdir -p "$O" "$here/review/audit"
F() { "$@" 2>&1 | grep -v "Unexpected value\|RuntimeWarning\|Warning:"; }
echo "== arm and hand gate"
F "$G" "$here/scripts/arm_hand_gate.py" "$here/work/floor_$tag.glb" "$O/arm_hand_$tag.json" --side "L= L " --side "R= R " \
  --outer-only --arm-names Clavicle,UpperArm,Forearm,Hand,Finger,Thumb,Index,Middle,Ring,Pinky,Twist,Staff | tail -40
echo "== run_gates"
bash "$S/gates/run_gates.sh" "$here/export/rob_succubus.glb" --config "$here/gates.json" --out "$O" > "$here/work/gates_$tag.log" 2>&1
echo "run_gates exit $?"; head -5 "$O/gates.md"
echo "== motion audit"
F "$G" "$S/motion_audit.py" "$here/export/rob_succubus.glb" --out "$here/review/audit" > /dev/null
echo "== texture quality"
F "$G" "$S/texture_quality.py" "$here/export/rob_succubus.glb" --json "$here/review/texture_quality_$tag.json" | tail -6
echo "== reduction uv audit"
F "$G" "$S/reduction_uv_audit.py" "$here/export/rob_succubus.glb" "$here/export/rob_succubus_lod0.glb" --json "$O/reduction_uv_$tag.json" | tail -8
echo "== floor and gait"
F "$G" "$here/scripts/floor_gait.py" "$here/export/rob_succubus.glb" "$O/floor_gait_$tag.json"
echo "== done"
