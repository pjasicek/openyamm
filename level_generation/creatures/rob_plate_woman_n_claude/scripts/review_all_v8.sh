#!/usr/bin/env bash
# v8 review: viewer, shots, gates and grip audit of every tier, then the death sheet and the C neck sheet.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude
bash $P/scripts/review_pw.sh v8 > $P/work/review_v8.log 2>&1
echo "review exit $?" >> $P/work/review_v8.log
bash $P/scripts/death_shots_pw.sh v8 > $P/work/death_v8.log 2>&1
echo "death exit $?" >> $P/work/death_v8.log
bash $P/scripts/neck_shots_pw.sh v8 > $P/work/neck_v8.log 2>&1
echo "neck exit $?" >> $P/work/neck_v8.log
echo ALLDONE
