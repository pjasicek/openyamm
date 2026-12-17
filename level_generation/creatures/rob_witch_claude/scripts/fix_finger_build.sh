#!/usr/bin/env bash
# The 2026-12-12 wand/staff fist fix ("what is the finger"): Witch v9 and Succubus v8 built through heavy slots, then
# the checks of post_build_l4.sh for both. Fix candidates: nothing is installed.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; W=$R/rob_witch_claude; S=$R/rob_succubus_claude
( export TOKEN=$(cat $W/work/fix_anim_lease_token.txt)
  timeout 3600 $R/rise_of_baa/scripts/heavyslot.sh 16 bash $W/scripts/build_runtime.sh $W/work/final_v5h.blend v9 \
    > $W/work/build_v9.log 2>&1; echo "WITCH BUILD exit $?" ) &
( export TOKEN=$(cat $S/work/fix_anim_lease_token.txt)
  timeout 3600 $R/rise_of_baa/scripts/heavyslot.sh 16 bash $S/scripts/build_runtime_su.sh $S/work/staff_v1.blend v8 \
    > $S/work/build_v8.log 2>&1; echo "SUCCUBUS BUILD exit $?" ) &
wait
tail -4 $W/work/build_v9.log; tail -4 $S/work/build_v8.log
bash $S/scripts/post_build_l4.sh v9 v8 > $W/work/post_build_v9.log 2>&1
echo "POST exit $?"; tail -8 $W/work/post_build_v9.log
