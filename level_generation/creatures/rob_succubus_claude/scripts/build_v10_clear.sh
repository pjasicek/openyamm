#!/usr/bin/env bash
# Succubus v10 (2026-12-12): v9 plus staff_clear.py in Walking and Running (8 deg),
# built through a priority heavy slot, then the Succubus checks. A fix candidate: nothing is installed.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; S=$R/rob_succubus_claude
export TOKEN=$(cat $S/work/fix_anim_lease_token.txt)
export HEAVYSLOT_PRIO=1
$R/rise_of_baa/scripts/heavyslot.sh 16 timeout 3600 bash $S/scripts/build_runtime_su.sh $S/work/staff_v1.blend v10 \
  > $S/work/build_v10.log 2>&1
echo "BUILD exit $?"; grep -E "CLEAR|WINDING" $S/work/build_v10.log
bash $S/scripts/post_build_su.sh v10 > $S/work/post_build_v10.log 2>&1
echo "POST exit $?"; tail -n 6 $S/work/post_build_v10.log
