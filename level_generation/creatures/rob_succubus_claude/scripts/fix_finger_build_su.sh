#!/usr/bin/env bash
# The 2026-12-12 staff fist fix ("what is the finger", shared with the Witch): Succubus v8 through a priority heavy slot,
# then the Succubus checks. A fix candidate: nothing is installed.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; S=$R/rob_succubus_claude
export TOKEN=$(cat $S/work/fix_anim_lease_token.txt)
export HEAVYSLOT_PRIO=1
$R/rise_of_baa/scripts/heavyslot.sh 16 timeout 3600 bash $S/scripts/build_runtime_su.sh $S/work/staff_v1.blend v8 \
  > $S/work/build_v8.log 2>&1
echo "BUILD exit $?"; tail -n 4 $S/work/build_v8.log
bash $S/scripts/post_build_su.sh v8 > $S/work/post_build_v8.log 2>&1
echo "POST exit $?"; tail -n 6 $S/work/post_build_v8.log
