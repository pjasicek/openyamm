#!/bin/bash
# Lane L1 batch 3: claim the wave-2 R, V and N families' leases (absolute project paths; tokens into each
# references_hd/work/), and copy the troglodyte's Meshy masters (*_clean.png) under the standard names.
# The Spider and the Fire Elemental are leased by L8: lane L1 writes only their references_hd (no claim here).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for fam in plate_woman corrupted_elf druid dwarf outlaw troll troglodyte crimson_lord ancient_vampire wraith gorgon \
           witch wolf_raider fallen_angel blooddrinker manticore water_spirit eye; do
    P=$C/rob_${fam}_claude
    mkdir -p "$P/references_hd/work"
    if [ -s "$P/references_hd/work/lease_token.txt" ]; then
        echo "rob_$fam: already claimed"
        continue
    fi
    out=$(python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py claim --project "$P" \
        --identity "engine:rob_$fam" --owner rob_L1 2>&1)
    token=$(echo "$out" | grep -o '"token": "[^"]*"' | cut -d'"' -f4)
    if [ -n "$token" ]; then
        echo "$token" > "$P/references_hd/work/lease_token.txt"
        echo "rob_$fam: claimed"
    else
        echo "rob_$fam: CLAIM FAILED: $out"
    fi
done
T=$C/mm9_troglodyte_claude/references_hd
D=$C/rob_troglodyte_claude/references_hd/base_masters
mkdir -p "$D"
for v in 00_three_quarter 01_front 02_back 03_left 04_right; do
    cp "$T/${v}_clean.png" "$D/$v.png"
done
sha256sum "$D"/*.png
