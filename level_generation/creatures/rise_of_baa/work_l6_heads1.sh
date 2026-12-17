#!/usr/bin/env bash
# Lane L6: head retextures (10 credits each) for servant, devotee, prophet (tier a), one submit each, poll, download.
# Each family's work/head_submit.sh never resubmits a job already recorded in creature_3d_progress.json.
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for f in servant devotee prophet; do
    echo "== $f"
    bash $C/rob_${f}_claude/work/head_submit.sh
done
