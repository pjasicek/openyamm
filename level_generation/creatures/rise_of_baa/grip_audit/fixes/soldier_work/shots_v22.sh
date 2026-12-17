#!/usr/bin/env bash
# Grip fixes: viewer sheets of soldier candidate v22's left hand, spear and glaive: the grips, the let-go frames and
# the frames where the shaft leaves the hand.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
bash "$D/shots.sh" v22 spear 0.7 AttackThrust:0.25 AttackThrust:0.42 Attack2:0.23 Attack2:0.336 Attack2:0.4
bash "$D/shots.sh" v22 glaive 0.7 Attack:0.167 Attack:0.35 Attack:0.542 Attack:0.562 Attack2:0.23
