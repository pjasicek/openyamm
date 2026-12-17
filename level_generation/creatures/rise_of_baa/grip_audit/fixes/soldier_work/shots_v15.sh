#!/usr/bin/env bash
# Grip fixes: viewer sheets of soldier candidate v15's left hand, spear and glaive, at the moments that matter.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/grip_audit/fixes/soldier_work
bash "$D/shots.sh" v15 spear 0.7 AttackThrust:0.25 AttackThrust:0.42 Attack2:0.23 Attack2:0.4
bash "$D/shots.sh" v15 glaive 0.7 Attack:0.167 Attack:0.35 Attack:0.542 Attack2:0.23
