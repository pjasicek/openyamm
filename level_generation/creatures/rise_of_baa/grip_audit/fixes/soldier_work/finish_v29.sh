#!/usr/bin/env bash
# Grip fixes: the soldier's candidate v29 (v28 plus, in the AttackThrust pass, the wrist moved 8 cm down and off the
# glaive's head from 0.13 to 0.66 s, eased in and out: in that clip the left hand's place is where the glaive's blade
# and hook are; nudge_search.py found nothing shorter clears them). Glaive verdict with AttackThrust, the touch audit of
# both props, side gates, sheets (the installed body's and v23's touch audits are in touch_*_installed/v23.txt).
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
M=/home/pjasicek/github/OpenYAMM/assets_source/engine/models
echo "== glaive L on every attack clip"
python3 "$D/offhand_verdict.py" "$D/gate_glaive_L_v29.json" --support "$D/support_v29.glb.support.json" \
    --clips Attack,Attack2,AttackThrust | cut -c1-330
for p in spear glaive; do
    "$G" "$D/touch_audit.py" "$D/support_v29.glb" "$M/rob_soldier_$p.glb" "$D/support_v29.glb.support.json" \
        AttackThrust,Attack,Attack2 > "$D/touch_${p}_v29.txt" 2>&1 &
done
wait
for p in spear glaive; do
    echo "== touch $p v29"
    cat "$D/touch_${p}_v29.txt"
done
bash "$D/side_gates.sh" v29
bash "$D/shots.sh" v29 spear 0.7 AttackThrust:0.167 AttackThrust:0.25 AttackThrust:0.42 Attack2:0.23 Attack2:0.336 \
    Attack2:0.4
bash "$D/shots.sh" v29 glaive 0.7 AttackThrust:0.167 AttackThrust:0.208 AttackThrust:0.615 Attack:0.167 Attack:0.35 \
    Attack2:0.23
