#!/bin/bash
# Lane L1, 2026-12-10: record the Cerberus selection, then release every lease lane L1 holds (the sets are reported).
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
python3 $C/rise_of_baa/scripts/l1_record_masters.py $C/rob_cerberus_claude tier_a=. \
    --note gate="R masters, edits of hh_hound_claude's masters (one head: the extra heads share its paint); outline gate passed unresampled; RGB zeroed" > /dev/null
release() {
    local fam=$1 tok=$2
    python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py release --project $C/rob_${fam}_claude \
        --token "$(cat "$tok")" > /dev/null 2>&1 && echo "released rob_$fam" || echo "release FAILED rob_$fam"
}
release archpriest $C/rob_archpriest_claude/scripts/l1_lease_token.txt
release devil $C/rob_devil_claude/scripts/l1_lease_token.txt
for fam in winged_priest imp brute_goblin cerberus recruit crossbowman crusader devotee prophet servant swordsman; do
    release $fam $C/rob_${fam}_claude/references_hd/work/l1_lease_token.txt
done
