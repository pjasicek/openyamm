#!/bin/bash
# Lane L1, 2026-12-11: restore tier C's corrective 01/02 (raw/fix1_*) after l1_haze_clear.py re-read its older
# pre_haze backups (the RUN 2 views) and wrote them over the fix. The stale backups move to raw/pre_haze_run2/.
set -eu
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_plate_woman_n_claude/references_hd/tier_c
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
mkdir -p $R/raw/pre_haze_run2
mv $R/raw/pre_haze/01_front.png $R/raw/pre_haze_run2/01_front.png
mv $R/raw/pre_haze/02_back.png $R/raw/pre_haze_run2/02_back.png
cp $R/raw/fix1_01_front.png $R/01_front.png
cp $R/raw/fix1_02_back.png $R/02_back.png
python3 $S/l1_haze_clear.py $R/01_front.png $R/02_back.png
bash $S/l1_plate_n_finish.sh tier_c | grep -v "clear 0"
