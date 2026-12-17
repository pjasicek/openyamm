#!/bin/bash
# Lane L1, 2026-12-11: release the rob_L1 leases of the Archdevil and the Executioner once their masters are reported.
set -u
for f in archdevil executioner; do
    P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_${f}_claude
    T=$P/references_hd/work/lease_token.txt
    [ -s $T ] || { echo "$f: no lease"; continue; }
    if python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py release --project $P --token $(cat $T) > /dev/null 2>&1; then
        mv $T $P/references_hd/work/lease_token_released.txt
        echo "$f: released"
    else
        echo "$f: release FAILED"
    fi
done
python3 /home/pjasicek/github/OpenYAMM/level_generation/update_gitignore.py | tail -n 1
