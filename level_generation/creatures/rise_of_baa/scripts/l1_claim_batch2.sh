#!/bin/bash
# Lane L1 batch 2: claim the R families' leases (absolute project paths); tokens into each references_hd/work/.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for fam in servant devotee prophet recruit crossbowman swordsman crusader brute_goblin; do
    P=$C/rob_${fam}_claude
    mkdir -p "$P/references_hd/work"
    out=$(python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py claim --project "$P" \
        --identity "engine:rob_$fam" --owner rob_L1 2>&1)
    token=$(echo "$out" | grep -o '"token": "[^"]*"' | cut -d'"' -f4)
    if [ -n "$token" ]; then
        echo "$token" > "$P/references_hd/work/l1_lease_token.txt"
        echo "rob_$fam claimed"
    else
        echo "rob_$fam FAILED: $out"
    fi
done
