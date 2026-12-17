#!/usr/bin/env bash
# Grip fixes: install the passed right-hand fixes one family after the other (install_grip_fix.sh: export,
# tools/install_model.py --engine, all-worlds actor validation, viewer and composite row, check_viewer,
# check_composite). Stops at the first family that fails.
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
I=$c/rise_of_baa/scripts/install_grip_fix.sh
for pair in wraith:fist_v2 troll:fist_v3 fallen_angel:fist_v2 corrupted_angel:fist_v2 crusader:fist_v2; do
    fam=${pair%%:*}; v=${pair##*:}
    echo "=== $fam ($v)"
    bash "$I" "$fam" "$c/rob_${fam}_claude/work/grip/$v.glb" > "$c/rob_${fam}_claude/work/grip/install.log" 2>&1
    tail -6 "$c/rob_${fam}_claude/work/grip/install.log"
done
