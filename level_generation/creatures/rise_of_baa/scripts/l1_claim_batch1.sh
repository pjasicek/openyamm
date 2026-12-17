#!/bin/bash
# Lane L1, batch 1: create the five project folders and claim their leases.
set -u
REPO=/home/pjasicek/github/OpenYAMM
for fam in devil horned_demon archpriest soldier winged_priest; do
    mkdir -p "$REPO/level_generation/creatures/rob_${fam}_claude/references_hd" \
             "$REPO/level_generation/creatures/rob_${fam}_claude/scripts"
    python3 "$REPO/tools/creature_workspace.py" claim \
        --project "$REPO/level_generation/creatures/rob_${fam}_claude" \
        --identity "engine:rob_${fam}" --owner rob_L1
    echo "claim rob_${fam}: exit $?"
done
