#!/usr/bin/env bash
# Lane F1, devil: a tighter right fist on the whip, the handle left where r6 put it. grip_solve_dv.py solve with the
# fingers' target radius about the handle set by FINGER_GAP (r6: +0.002 m), its finger quaternions merged into r6's
# grip_v2.json (handle placement fields unchanged), fist_dv.py keys on <body> (constant fist keys in every clip), then
# the grip gate (front cover 35).
# Usage: devil_tight.sh <tag> <gap m> <body glb> <work dir> [solver script]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
P=$repo/level_generation/creatures/rob_devil_claude
S=$repo/level_generation/creatures/rise_of_baa/scripts
tag=$1; gap=$2; body=$3; W=$4; solver=${5:-$P/scripts/grip_solve_dv.py}
mkdir -p "$W"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
FINGER_GAP=$gap "$G" "$solver" solve "$P/work/dv_body_tex.glb" "$W/grip_$tag.json" > "$W/grip_$tag.log" 2>&1
grep GRIPSOLVE "$W/grip_$tag.log" | cut -c1-300
python3 "$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1/merge_quats.py" "$P/work/grip_v2.json" \
    "$W/grip_$tag.json" "$W/grip_${tag}_m.json"
"$G" "$P/scripts/fist_dv.py" keys "$body" "$W/fist_$tag.glb" "$W/grip_${tag}_m.json" | tail -1
"$G" "$S/grip_audit_gate.py" "$W/fist_$tag.glb" --side R --handle-joints '^Whip_Grip$' --json "$W/gate_$tag.json" \
    > "$W/gate_$tag.txt" 2>&1
grep -E "^Standing|GRIPAUDIT" "$W/gate_$tag.txt" | cut -c1-260
