#!/usr/bin/env bash
# One sword-fist trial on a seated pre-fist GLB (sword_seat.py output, Bip01 names): sword_ref -> grip names (grip_names.py) ->
# fist_solve_rob.py with the given args -> the validated grip gate (grip_audit_gate.py --side R) on chosen clips.
# Usage: scripts/fist_try_pw.sh <seated glb> <trial name> [fist_solve_rob args...]   Env: CLIPS (default Standing,AttackMelee)
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; repo="$(cd -- "$here/../../.." && pwd)"
G="$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python"; R="$repo/level_generation/creatures/rise_of_baa/scripts"
IN="$1"; name="$2"; shift 2; O="$here/work/fist"; mkdir -p "$O"
python3 "$here/scripts/sword_ref.py" "$IN" Sword "$O/ref_$name.glb" | head -1
python3 "$here/scripts/grip_names.py" "$IN" "$O/in_$name.glb" --to-grip | tail -1
"$G" "$R/fist_solve_rob.py" "$O/in_$name.glb" "$O/ref_$name.glb" "$O/out_$name.glb" --socket Sword --side R "$@" 2>&1 \
  | grep -E "PLACE|MCP centroid|clearance|WROTE|Error|error|finger|thumb" | cut -c1-240
"$G" "$R/grip_audit_gate.py" "$O/out_$name.glb" --side R --prop "$O/ref_$name.glb" --node Sword \
  --clips "${CLIPS:-Standing,AttackMelee}" --json "$O/gate_$name.json" > "$O/gate_$name.txt" 2>&1
echo "GATE exit $?"; grep -vE "Warning|warn" "$O/gate_$name.txt" | tail -12 | cut -c1-250
