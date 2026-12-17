#!/usr/bin/env bash
# Lane L6: crossbowman head retextures. The first run (13:30) was refused locally on the project write lock (a head
# layout job held it) before any submit, so nothing was recorded. Wait until the lock is free, then run head_submit.sh
# (which never resubmits a recorded job).
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_crossbowman_claude
until flock -n $P/.creature_3d_write.lock true; do sleep 20; done
echo "lock free $(date +%H:%M:%S)"
bash $P/work/head_submit.sh
