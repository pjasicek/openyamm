#!/usr/bin/env bash
# Grip fixes: side gates of a soldier support-hand candidate against the installed body: the project's arm and hand
# gate (both sides) and the props in the body (prop_body_rob.py with the right hand left out, so the left hand's skin
# counts: a shaft through the left hand shows), spear and glaive; diffs printed.
# Usage: side_gates.sh <version>
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
D=$repo/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
AH=$repo/level_generation/creatures/rob_soldier_claude/scripts/arm_hand_gate.py
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
v=$1
body=$repo/assets_source/engine/models/rob_soldier.glb
out=$D/side_$v
mkdir -p "$out"
if [ ! -f "$D/side_before/arm_hand.log" ]; then
    mkdir -p "$D/side_before"
    python3 "$AH" "$body" "$D/side_before/arm_hand.json" --side "L= L " --side "R= R " > "$D/side_before/arm_hand.log" 2>&1 &
    for p in spear glaive; do
        "$G" "$S/prop_body_rob.py" "$body" "$repo/assets_source/engine/models/rob_soldier_$p.glb" \
            "$D/side_before/prop_body_$p.json" --socket Xbase --hand "Bip01 R Hand" > "$D/side_before/prop_body_$p.log" 2>&1 &
    done
fi
python3 "$AH" "$D/support_$v.glb" "$out/arm_hand.json" --side "L= L " --side "R= R " > "$out/arm_hand.log" 2>&1 &
for p in spear glaive; do
    "$G" "$S/prop_body_rob.py" "$D/support_$v.glb" "$repo/assets_source/engine/models/rob_soldier_$p.glb" \
        "$out/prop_body_$p.json" --socket Xbase --hand "Bip01 R Hand" > "$out/prop_body_$p.log" 2>&1 &
done
wait
echo "== arm and hand (before <, after >)"
diff "$D/side_before/arm_hand.log" "$out/arm_hand.log" | grep "^[<>]" | cut -c1-230
for p in spear glaive; do
    echo "== $p in body, left hand included (before <, after >)"
    diff <(grep "prop in body" "$D/side_before/prop_body_$p.log") <(grep "prop in body" "$out/prop_body_$p.log") | cut -c1-200
done
