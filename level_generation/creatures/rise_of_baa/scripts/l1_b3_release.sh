#!/bin/bash
# Lane L1 batch 3: release the rob_L1 leases of the batch-3 families whose masters are reported (the production
# lanes claim them next). The Spider, Fire Elemental, Soldier and Zombie leases are not L1's and are left alone.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for f in plate_woman corrupted_elf druid dwarf outlaw troll troglodyte crimson_lord ancient_vampire wraith gorgon \
         fallen_angel blooddrinker manticore water_spirit eye witch wolf_raider succubus; do
    P=$C/rob_${f}_claude
    T=$P/references_hd/work/lease_token.txt
    if [ ! -s $T ]; then
        echo "$f: no token"
        continue
    fi
    if python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py release --project $P --token $(cat $T) > /dev/null 2>&1; then
        mv $T $P/references_hd/work/lease_token_released.txt
        echo "$f: released"
    else
        echo "$f: release FAILED"
    fi
done
