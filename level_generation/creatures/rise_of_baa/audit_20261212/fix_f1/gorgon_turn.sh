#!/usr/bin/env bash
# Lane F1 (gorgon): cant the bow about its riser (socket_turn.py) by each given angle and run the grip gate with the
# string clearance on the clips given in CLIPS (default Attack,Standing,Walking,Hit). Usage: gorgon_turn.sh <deg>...
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
W=$repo/level_generation/creatures/rob_gorgon_claude/work/grip_f1
mkdir -p "$W"
export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3 MKL_NUM_THREADS=3
one() {
    local d=$1
    "$G" "$S/socket_turn.py" "$repo/assets_source/engine/models/rob_gorgon.glb" "$W/turn_$d.glb" --socket Bow --axis y \
        --deg "$d" > /dev/null
    "$G" "$S/grip_audit_gate.py" "$W/turn_$d.glb" --side L --prop "$repo/assets_source/worlds/mm7/models/mm7_m282_bow.glb" \
        --node Bow --string-joints '^String' --clips "${CLIPS:-Attack,Standing,Walking,Hit}" > "$W/turn_$d.txt" 2>&1
    echo "== turn $d"; grep -E "^(Attack|Standing|Walking|Hit|Fidget|Running)" "$W/turn_$d.txt" | sed 's/  */ /g' | \
        sed -E 's/\| wrap.*thumb/| thumb/'
}
for d in "$@"; do one "$d" & done
wait
