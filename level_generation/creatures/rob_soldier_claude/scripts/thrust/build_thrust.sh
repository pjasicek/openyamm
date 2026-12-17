#!/usr/bin/env bash
# Tier A thrust (AttackThrust) chain for one version: donor retarget (work/thrust/thrust_<v>.json) on the B_* target,
# bone names back, spear alignment, left grip, recovery = the thrust played back, floor lift, half-joint helpers, shared gates (gates_thrust.json), gate summary.
# Usage: [SKIP_DONOR=1] [GRIP_GAP=m] [REACH="dx dy dz t0 t1 t2 t3"] scripts/thrust/build_thrust.sh <version, e.g. v4> <align t0 t1 t2 t3> [yaw deg]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_soldier_claude
V=$1; shift
W=$P/work/thrust
if [ "${SKIP_DONOR:-0}" != 1 ]; then
    python3 $R/level_generation/creatures/audit_mm678_20261111/fixes/attack_tools/donor_attack.py $W/thrust_$V.json > $W/thrust_${V}_donor.log 2>&1
fi
grep -A2 '"floor_lift_m"\|"foot_low_m"' $W/thrust_${V}_donor.log | head -6 || true
python3 $P/scripts/rename_bones.py $W/thrust_${V}_B.glb $W/thrust_$V.glb to_bip
python3 $P/scripts/thrust/align_spear.py $W/thrust_$V.glb AttackThrust $P/export/rob_soldier_spear.glb \
    $W/thrust_${V}_aligned.glb "$1" "$2" "$3" "$4" 0 0.6 "${5:-0}" | tail -1
GRIP_IN=$W/thrust_${V}_aligned.glb
if [ -n "${REACH:-}" ]; then    # REACH="dx dy dz t0 t1 t2 t3": right wrist moved out before the left grip
    python3 $P/scripts/thrust/reach_forward.py $W/thrust_${V}_aligned.glb AttackThrust $W/thrust_${V}_reach.glb $REACH | head -1
    GRIP_IN=$W/thrust_${V}_reach.glb
fi
python3 $P/scripts/thrust/attack_grip.py $GRIP_IN $P/export/rob_soldier_spear.glb \
    $W/thrust_${V}_grip.glb $W/thrust_${V}_grip.json > $W/thrust_${V}_grip.log 2>&1
tail -2 $W/thrust_${V}_grip.log
python3 $P/scripts/thrust/retime_return.py $W/thrust_${V}_grip.glb AttackThrust $W/thrust_${V}_return.glb
python3 $P/scripts/thrust/floor_fix.py $W/thrust_${V}_return.glb AttackThrust $W/thrust_${V}_floor.glb
python3 $P/scripts/thrust/helper_keys.py $W/thrust_${V}_floor.glb $W/thrust_${V}_final.glb AttackThrust   # half-joint helpers
mkdir -p $P/review/gates/thrust_${V}
cd $R    # run_creature_blender.sh takes the script path relative to the repo
tools/run_creature_blender.sh --token 9d9eb5b81b2e48e0b8d0c755cc0af12a level_generation/creatures/rob_soldier_claude/scripts/gates_blender.py \
    $W/thrust_${V}_final.glb --config $P/gates_thrust.json --out $P/review/gates/thrust_${V} | tail -1 || true    # a FAIL row exits 1
python3 $P/scripts/thrust/clip_gate_summary.py $P/review/gates/thrust_${V}/gates.json AttackThrust
python3 $P/scripts/arm_hand_gate.py $W/thrust_${V}_final.glb $P/review/gates/arm_hand_${V}.json --side 'L= L ' --side 'R= R ' --clips AttackThrust | grep '^AttackThrust'
