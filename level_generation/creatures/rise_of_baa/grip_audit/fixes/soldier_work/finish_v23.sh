#!/usr/bin/env bash
# Grip fixes: the soldier's chosen support-hand candidate v23 (support_hand_rob.py as in support_hand_rob_v23.py,
# solve.sh v23 --fps 240 --out-clear-palm 0.12, FIST_R 0.016, A2_ARGS "--follow --max-slide 0.3 --min-hold 0.12"):
# its side gates, sheets at the same moments as the before sheets, and the left hand's nearest approach to the spear
# and the right arm in Attack2's let-go.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
bash "$D/side_gates.sh" v23
bash "$D/shots.sh" v23 spear 0.7 AttackThrust:0.25 AttackThrust:0.42 Attack2:0.23 Attack2:0.336 Attack2:0.4
bash "$D/shots.sh" v23 glaive 0.7 Attack:0.167 Attack:0.35 Attack:0.542 Attack:0.562 Attack2:0.23
echo "== nearest approach (installed, then v23)"
for b in /home/pjasicek/github/OpenYAMM/assets_source/engine/models/rob_soldier.glb "$D/support_v23.glb"; do
    "$G" "$D/near_probe.py" "$b" /home/pjasicek/github/OpenYAMM/assets_source/engine/models/rob_soldier_spear.glb \
        Attack2:0.313 Attack2:0.323 Attack2:0.333 Attack2:0.344 Attack2:0.354 AttackThrust:0.42 AttackThrust:0.573
done
