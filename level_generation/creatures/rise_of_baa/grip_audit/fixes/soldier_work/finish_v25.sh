#!/usr/bin/env bash
# Grip fixes: the soldier's candidate v25 (v23 with the AttackThrust pass clearing both props: the coordinator found the
# glaive's haft 2.1 cm into the open left hand at AttackThrust 0.167 s in v23). Glaive verdict on AttackThrust too, the
# left hand's nearest approach to both props there, side gates, sheets.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
M=/home/pjasicek/github/OpenYAMM/assets_source/engine/models
echo "== glaive L on every attack clip"
python3 "$D/offhand_verdict.py" "$D/gate_glaive_L_v25.json" --support "$D/support_v25.glb.support.json" \
    --clips Attack,Attack2,AttackThrust | cut -c1-330
echo "== AttackThrust nearest approach, v23 then v25 (glaive, then spear)"
for v in v23 v25; do
    for p in glaive spear; do
        echo "-- $v $p"
        "$G" "$D/near_probe.py" "$D/support_$v.glb" "$M/rob_soldier_$p.glb" AttackThrust:0.146 AttackThrust:0.167 \
            AttackThrust:0.188 AttackThrust:0.25 AttackThrust:0.42 AttackThrust:0.573
    done
done
bash "$D/side_gates.sh" v25
bash "$D/shots.sh" v25 spear 0.7 AttackThrust:0.167 AttackThrust:0.25 AttackThrust:0.42 Attack2:0.23 Attack2:0.336 \
    Attack2:0.4
bash "$D/shots.sh" v25 glaive 0.7 AttackThrust:0.167 Attack:0.167 Attack:0.35 Attack:0.542 Attack:0.562 Attack2:0.23
