#!/usr/bin/env bash
# Grip fixes: the soldier's candidate v28 (the clearance measured against the props' surface: the shaft by its radius,
# a blade or head off it by the nearest point; the AttackThrust pass clears both props, for the coordinator's glaive
# touch at AttackThrust 0.167 s). Glaive verdict with AttackThrust, the touch audit of both props (installed body, v23,
# v28), side gates, sheets.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
M=/home/pjasicek/github/OpenYAMM/assets_source/engine/models
echo "== glaive L on every attack clip"
python3 "$D/offhand_verdict.py" "$D/gate_glaive_L_v28.json" --support "$D/support_v28.glb.support.json" \
    --clips Attack,Attack2,AttackThrust | cut -c1-330
for v in v23 v28; do
    for p in spear glaive; do
        "$G" "$D/touch_audit.py" "$D/support_$v.glb" "$M/rob_soldier_$p.glb" "$D/support_$v.glb.support.json" \
            AttackThrust,Attack,Attack2 > "$D/touch_${p}_$v.txt" 2>&1 &
    done
done
echo '{"clips": {}}' > "$D/no_support.json"
for p in spear glaive; do
    "$G" "$D/touch_audit.py" "$M/rob_soldier.glb" "$M/rob_soldier_$p.glb" "$D/no_support.json" \
        AttackThrust,Attack,Attack2 > "$D/touch_${p}_installed.txt" 2>&1 &
done
wait
for f in installed v23 v28; do
    for p in spear glaive; do
        echo "== touch $p $f"
        cat "$D/touch_${p}_$f.txt"
    done
done
bash "$D/side_gates.sh" v28
bash "$D/shots.sh" v28 spear 0.7 AttackThrust:0.167 AttackThrust:0.25 AttackThrust:0.42 Attack2:0.23 Attack2:0.336 \
    Attack2:0.4
bash "$D/shots.sh" v28 glaive 0.7 AttackThrust:0.167 AttackThrust:0.229 Attack:0.167 Attack:0.35 Attack:0.542 \
    Attack2:0.23
