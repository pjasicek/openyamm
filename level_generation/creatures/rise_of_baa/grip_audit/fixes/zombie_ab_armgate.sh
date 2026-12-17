#!/usr/bin/env bash
# Grip fixes: the zombie's own arm and hand gate (tier_c/scripts/arm_hand_gate.py; the crusader's copy that after.sh
# falls back to stops on this rig: the A/B zombie has no right hand, only the left side is gated) on the installed A/B body and on the grip-fixed candidate, then the diff.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
AH=$c/rob_zombie_claude/tier_c/scripts/arm_hand_gate.py
out=$c/rise_of_baa/grip_audit/fixes/zombie_ab_after
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4
python3 "$AH" "$repo/assets_source/engine/models/rob_zombie.glb" "$out/arm_hand_before.json" --side L=_L_ \
    > "$out/arm_hand_before.log" 2>&1 &
python3 "$AH" "$c/rob_zombie_claude/work/grip/fist_ab_v3.glb" "$out/arm_hand_after.json" --side L=_L_ \
    > "$out/arm_hand_after.log" 2>&1 &
wait
tail -n 14 "$out/arm_hand_after.log" | cut -c1-200
echo "== diff before/after"
diff "$out/arm_hand_before.log" "$out/arm_hand_after.log" | cut -c1-200
