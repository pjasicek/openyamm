#!/usr/bin/env bash
# Lane F1: swordsman fist solves over the handle's distance from the knuckles (--channel-back cm), Standing gate only.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
W=$repo/level_generation/creatures/rob_swordsman_claude/work/grip
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
one() {
    local v=$1; shift
    "$G" "$S/fist_solve_rob.py" "$repo/assets_source/engine/models/rob_swordsman.glb" \
        "$repo/assets_source/worlds/mm7/models/mm7_m406_sword.glb" "$W/fist_$v.glb" --socket Sword "$@" \
        > "$W/fist_$v.log" 2>&1
    "$G" "$S/grip_audit_gate.py" "$W/fist_$v.glb" --side R --prop "$repo/assets_source/worlds/mm7/models/mm7_m406_sword.glb" \
        --node Sword --clips Standing --json "$W/gate_$v.json" > "$W/gate_$v.txt" 2>&1
    echo "== $v $*"
    grep -E "^PLACE|^finger|^thumb" "$W/fist_$v.log" | cut -c1-200
    grep -E "^Standing" "$W/gate_$v.txt"
}
COMMON="--radius 0.013 --grip -0.075,0.085 --place --keep-motion --thumb-min-flex 15 --wrap"
one f1d1 $COMMON --channel-back 1.0 --open 20 &
one f1d2 $COMMON --channel-back 0.5 --open 20 &
one f1d3 $COMMON --channel-back 1.0 --open 20 --palm-clear 0.4 &
one f1d4 $COMMON --channel-back 0.5 --open 20 --palm-clear 0.6 &
wait
