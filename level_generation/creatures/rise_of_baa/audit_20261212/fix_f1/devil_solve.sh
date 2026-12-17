#!/usr/bin/env bash
# Lane F1, devil (Pit Fiend): a tighter right fist round the whip grip, the handle kept where r6 put it.
# The whip handle (body vertices on Whip_Grip) as a prop in that joint's space (handle_to_prop.py), the fist solved by
# fist_solve_rob.py (constant keys in every clip, as fist_dv.py keys wrote them), then the grip gate (front cover 35).
# Usage: devil_solve.sh <v> <body glb> <work dir> [fist_solve_rob.py args]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
v=$1; body=$2; W=$3; shift 3
mkdir -p "$W"
[ -f "$W/whip_handle.glb" ] || "$G" "$S/handle_to_prop.py" "$body" "$W/whip_handle.glb" --joints '^Whip_Grip$'
"$G" "$S/fist_solve_rob.py" "$body" "$W/whip_handle.glb" "$W/fist_$v.glb" --socket Whip_Grip --radius 0.023 \
    --near 0.2 "$@" > "$W/fist_$v.log" 2>&1
echo "== $v exit $?"; grep -E "^finger|^thumb|skin clearance" "$W/fist_$v.log" | cut -c1-200
"$G" "$S/grip_audit_gate.py" "$W/fist_$v.glb" --side R --handle-joints '^Whip_Grip$' --json "$W/gate_$v.json" \
    > "$W/gate_$v.txt" 2>&1
grep -E "^Standing|^Attack|GRIPAUDIT" "$W/gate_$v.txt" | cut -c1-260
