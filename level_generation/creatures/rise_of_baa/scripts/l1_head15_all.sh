#!/bin/bash
# Lane L1, 2026-12-11: launch the seven head jobs of item 15 in parallel (queued by codex_slot.sh), wait for all.
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
bash $S/l1_head15_run.sh outlaw . xm1208 &
bash $S/l1_head15_run.sh outlaw tier_b xm1209 &
bash $S/l1_head15_run.sh outlaw tier_c xm1210 &
bash $S/l1_head15_run.sh troglodyte . xm1214 &
bash $S/l1_head15_run.sh troglodyte tier_b xm1215 &
bash $S/l1_head15_run.sh troglodyte tier_c xm1216 &
bash $S/l1_head15_run.sh ancient_vampire . xm1219 &
wait
echo "head15 codex done"
