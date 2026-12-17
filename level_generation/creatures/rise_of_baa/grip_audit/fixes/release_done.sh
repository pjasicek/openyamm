#!/usr/bin/env bash
# Grip fixes: release the leases of the families whose fix is installed (gorgon, zombie, wraith, troll, fallen angel).
# The corrupted angel (rob_L8's lease), the crusader and the soldier are released after their installs.
set -uo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
W=/home/pjasicek/github/OpenYAMM/tools/creature_workspace.py
L=$c/rise_of_baa/grip_audit/fixes/leases.txt
for pair in gorgon:4f559847b576425cb86ddb730b34acf1 zombie:ce825eaf20e641bebdc9a553060e60cd \
        wraith:68d45ae40a274a6a89254655b23f785c troll:05747e6e3a45475492fae3d509594ec9 \
        fallen_angel:f6429304614a4f489227c7df922335da; do
    fam=${pair%%:*}; tok=${pair##*:}
    out=$(python3 "$W" release --project "$c/rob_${fam}_claude" --token "$tok" 2>&1)
    echo "rob_$fam released $(date -u +%H:%M) :: $out" | tee -a "$L"
done
