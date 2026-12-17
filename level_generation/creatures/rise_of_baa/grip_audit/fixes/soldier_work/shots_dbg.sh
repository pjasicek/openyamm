#!/usr/bin/env bash
# Grip fixes, soldier: close-up shots of a debug thrust variant (dbg_thrust_<tag>.glb, the AttackThrust pass alone)
# with one prop: copied to support_<tag>.glb, the left-hand gate run for the sheet's header, shots.sh at the moments.
# Usage: shots_dbg.sh <tag> <spear|glaive> <dist m> Clip:t [...]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
D=$repo/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
t=$1; p=$2; dist=$3; shift 3
cp "$D/dbg_thrust_$t.glb" "$D/support_t$t.glb"
"$G" "$S/grip_audit_gate.py" "$D/support_t$t.glb" --side L --prop "$repo/assets_source/engine/models/rob_soldier_$p.glb" \
    --node Xbase --json "$D/gate_${p}_L_t$t.json" > "$D/gate_${p}_L_t$t.txt" 2>&1
bash "$D/shots.sh" "t$t" "$p" "$dist" "$@"
