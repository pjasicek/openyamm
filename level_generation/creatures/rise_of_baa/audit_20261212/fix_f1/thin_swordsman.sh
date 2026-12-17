#!/usr/bin/env bash
# Lane F1: swordsman sword with the grip thinned (rob copy), fist solved round it, Standing gate.
# Usage: thin_swordsman.sh <version> <scale> [solver args...]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
W=$repo/level_generation/creatures/rob_swordsman_claude/work/grip
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
v=$1; sc=$2; shift 2
P=$W/sword_thin$sc.glb
"$G" "$S/prop_thin_rob.py" "$repo/assets_source/worlds/mm7/models/mm7_m406_sword.glb" "$P" --scale "$sc" \
    --s-start -0.2 --s-lead -0.21 --s-end 0.2 --s-taper 0.21 --max-r 0.0145 | tail -1
r=$(python3 -c "print(round(0.013 * $sc, 4))")
"$G" "$S/fist_solve_rob.py" "$repo/assets_source/engine/models/rob_swordsman.glb" "$P" "$W/fist_$v.glb" --socket Sword \
    --radius "$r" "$@" > "$W/fist_$v.log" 2>&1
"$G" "$S/grip_audit_gate.py" "$W/fist_$v.glb" --side R --prop "$P" --node Sword --clips Standing \
    --json "$W/gate_$v.json" > "$W/gate_$v.txt" 2>&1
echo "== $v scale $sc R $r $*"
grep -E "^PLACE|^finger|^thumb" "$W/fist_$v.log" | cut -c1-200
grep -E "^Standing" "$W/gate_$v.txt"
