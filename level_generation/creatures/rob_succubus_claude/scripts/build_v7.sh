#!/usr/bin/env bash
# Succubus v7 (the hair highlights in the base colour): build through a heavy slot, then the Succubus checks.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; S=$R/rob_succubus_claude
export TOKEN=$(cat $S/scripts/l4_lease_token.txt)
timeout 3600 $R/rise_of_baa/scripts/heavyslot.sh 16 bash $S/scripts/build_runtime_su.sh $S/work/staff_v1.blend v7 \
  > $S/work/build_v7.log 2>&1
echo "BUILD exit $?"; tail -5 $S/work/build_v7.log
bash $S/scripts/post_build_su.sh v7 > $S/work/post_build_v7.log 2>&1
echo "POST exit $?"; tail -6 $S/work/post_build_v7.log
