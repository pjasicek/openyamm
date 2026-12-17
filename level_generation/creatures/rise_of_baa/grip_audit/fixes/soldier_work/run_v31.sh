#!/usr/bin/env bash
# Grip fixes: solve the soldier's candidate v31 (solve.sh with the thrust nudge), then finish_v31.sh.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
FIST_R=0.016 A2_ARGS="--follow --max-slide 0.3 --min-hold 0.12" \
    AT_ARGS="--follow --max-slide 0.45 --nudge 0.13,0.66,0.06,-0.04,0.034 --vector-spread" \
    bash "$D/solve.sh" v31 --fps 240 --out-clear-palm 0.12 2>&1 | grep -v "^SHAFT\|{'windows" | cut -c1-250
grep -h "^Attack2 {\|^AttackThrust {\|^Attack {" "$D/support_v31_p1.glb.log" "$D/support_v31_p2.glb.log" \
    "$D/support_v31.glb.log" | cut -c1-260
bash "$D/finish_v31.sh"
