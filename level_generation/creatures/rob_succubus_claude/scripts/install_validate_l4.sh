#!/usr/bin/env bash
# Install Witch v8 + Succubus v7 (install_l4.sh, through a heavy slot), then the all-worlds actor-model validation
# (rise_of_baa/scripts/validate_after_build.sh waits until no build of the shared tree runs).
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM/level_generation/creatures; S=$R/rob_succubus_claude
export TOKEN=$(cat $R/rob_witch_claude/scripts/l4_lease_token.txt)
timeout 2400 $R/rise_of_baa/scripts/heavyslot.sh 8 bash $S/scripts/install_l4.sh > $S/work/install_l4.log 2>&1
echo "INSTALL exit $?"; cut -c1-220 $S/work/install_l4.log
bash $R/rise_of_baa/scripts/validate_after_build.sh $S/work/validate_l4.log
echo "VALIDATE exit $?"; tail -6 $S/work/validate_l4.log | cut -c1-220
