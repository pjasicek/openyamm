#!/usr/bin/env bash
# Lane F1 (gorgon): bow canted <deg> about its riser, the left fist re-solved (the grip lane's settings from
# rob_gorgon_claude/work/grip/solve.sh plus extra args), the nocked arrow carried rigidly with the bow
# (follow_moved_socket.py --rigid), then the grip gate with string clearance on every clip.
# Usage: gorgon_solve.sh <version> <deg> [extra solver args]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
W=$repo/level_generation/creatures/rob_gorgon_claude/work/grip_f1
BOW=$repo/assets_source/worlds/mm7/models/mm7_m282_bow.glb
INST=$repo/assets_source/engine/models/rob_gorgon.glb
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
v=$1; d=$2; shift 2
mkdir -p "$W"
"$G" "$S/socket_turn.py" "$INST" "$W/turn_$v.glb" --socket Bow --axis y --deg "$d" | tail -1
"$G" "$S/fist_solve_rob.py" "$W/turn_$v.glb" "$BOW" "$W/fist_$v.glb" --side L --socket Bow \
    --radius 0.021 --grip -0.05,0.05 --near 0.06 --place --centre --wrap --pack --keep-motion "$@" > "$W/fist_$v.log" 2>&1
echo "solve exit $?"
grep -E "^finger|^thumb|skin clearance|placement" "$W/fist_$v.log" | cut -c1-200
"$G" "$S/follow_moved_socket.py" "$INST" "$W/fist_$v.glb" "$W/cand_$v.glb" --socket Bow --follower Arrow --rigid \
    > "$W/follow_$v.log" 2>&1
echo "follow exit $?"; grep -v "^WROTE" "$W/follow_$v.log" | cut -c1-160
"$G" "$S/grip_audit_gate.py" "$W/cand_$v.glb" --side L --prop "$BOW" --node Bow --string-joints '^String' \
    --json "$W/gate_$v.json" > "$W/gate_$v.txt" 2>&1
grep -v "^PROP\|^SIGN\|^HAND\|^PALM" "$W/gate_$v.txt" | sed 's/  */ /g' | cut -c1-260
