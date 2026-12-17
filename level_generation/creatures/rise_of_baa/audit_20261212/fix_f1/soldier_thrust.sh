#!/usr/bin/env bash
# Lane F1, soldier A: the left hand back on the spear through AttackThrust. The v3 support fix nudged the left wrist
# 8 cm off the shaft (0.13-0.66 s) to clear the glaive's head, but only tier A plays the thrust, with the spear.
# Steps: AttackThrust's left arm and fingers from the pre-support export (v2) into the current candidate (v5, F5's
# paint), support_hand_rob.py on AttackThrust with the spear only and no nudge (v31's other settings), then the
# off-hand gate rows and the touch audit for the spear.
# Usage: soldier_thrust.sh <v> [support_hand_rob.py args]
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
G=$repo/level_generation/creatures/claude_shared/gltf_venv/bin/python
S=$repo/level_generation/creatures/rise_of_baa/scripts
D=$repo/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
P=$repo/level_generation/creatures/rob_soldier_claude
W=$P/work/f1
mkdir -p "$W"
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
v=$1; shift
spear=$repo/assets_source/engine/models/rob_soldier_spear.glb
src=${SRC:-$P/export/rob_soldier_v5.glb}
if [ ! -f "$W/thrust_v2arm.glb" ]; then
    "$G" "$S/splice_clip_channels.py" "$src" "$P/work/grip/rob_soldier_export_before_grip.glb" "$W/thrust_v2arm.glb" \
        --clip AttackThrust --joints '^Bip01 L (Clavicle|UpperArm|Forearm|Hand|Finger|Index|Middle|Ring|Pinky|Thumb)'
fi
in=$W/thrust_v2arm.glb
if [ -n "${TARGET:-}" ]; then  # the shaft brought within TARGET x the left arm's length of the left shoulder
    "$G" "$S/shaft_to_shoulder.py" "$in" "$spear" "$W/thrust_${v}_reach.glb" --clip AttackThrust --socket Xbase \
        --target "$TARGET" ${WINDOW:+--window $WINDOW}
    "$G" "$P/scripts/thrust/helper_keys.py" "$W/thrust_${v}_reach.glb" "$W/thrust_${v}_reachh.glb" AttackThrust
    in=$W/thrust_${v}_reachh.glb
fi
"$G" "$S/support_hand_rob.py" "$in" "$W/thrust_$v.glb" --props "$spear" --socket Xbase --side L \
    --fist "${FIST:-$D/fist_L_0.016.glb.fist.json}" --clips AttackThrust --s-range=0.10,1.40 --fps 240 --out-clear-palm 0.12 \
    ${FOLLOW---follow} --max-slide 0.45 "$@" > "$W/thrust_$v.log" 2>&1
echo "support exit $?"; grep -E "^AttackThrust|lock_error" "$W/thrust_$v.log" | cut -c1-400
"$G" "$S/grip_audit_gate.py" "$W/thrust_$v.glb" --side L --prop "$spear" --node Xbase \
    --json "$W/gate_spear_L_$v.json" > "$W/gate_spear_L_$v.txt" 2>&1
python3 "$D/offhand_verdict.py" "$W/gate_spear_L_$v.json" --support "$W/thrust_$v.glb.support.json" \
    --clips AttackThrust | cut -c1-330
"$G" "$D/touch_audit.py" "$W/thrust_$v.glb" "$spear" "$W/thrust_$v.glb.support.json" AttackThrust 2>&1 | tail -3 \
    | cut -c1-300
"$G" "$P/scripts/arm_hand_gate.py" "$W/thrust_$v.glb" "$W/arm_hand_$v.json" --side 'L= L ' --side 'R= R ' \
    --clips AttackThrust 2>&1 | grep '^AttackThrust' | cut -c1-300
"$G" "$repo/level_generation/creatures/rise_of_baa/audit_20261212/fix_f1/shaft_reach_probe.py" "$W/thrust_$v.glb" \
    "$spear" Xbase AttackThrust 0.15 0.65 | awk '{print $3}' | sort -n | tail -1 | sed 's/^/shoulder-line max (x arm) /'
