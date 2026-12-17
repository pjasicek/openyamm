#!/bin/bash
# Lane L1 batch 3: record the selected masters' sha256 in each project's creature_3d_progress.json (not the Spider
# or Fire Elemental: L8 holds their projects; their masters are listed in the report instead).
#     l1_b3_record.sh [family ...]   (default: every family whose masters are final)
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
FAMS=${*:-"plate_woman corrupted_elf druid dwarf outlaw troll troglodyte wraith gorgon manticore crimson_lord ancient_vampire blooddrinker fallen_angel eye wolf_raider"}
for f in $FAMS; do
    P=$C/rob_${f}_claude
    args="tier_a=."
    [ -f $P/references_hd/tier_b/04_right.png ] && args="$args tier_b=tier_b"
    [ -f $P/references_hd/tier_c/04_right.png ] && args="$args tier_c=tier_c"
    [ -f $P/references_hd/prop_wings/02_back.png ] && args="$args prop_wings=prop_wings"
    python3 $S/l1_record_masters.py $P $args --note "gate=lane L1 batch 3, 2026-12-10; notes in references_hd/TIERS.md" | tail -n 1
done
