#!/usr/bin/env bash
# Lane B3 (T2R builds, 2026-12-12): claim the leases of the lane's families (owner rob_t2r_B3) and write each token to
# <project>/work/lease_t2r.txt. Budget 30 credits per family (the dragon may ask for more). Usage: b3_claim.sh [family...]
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
fams=("$@")
[[ ${#fams[@]} -eq 0 ]] && fams=(dragon drake skeleton earth_elemental zombie)
for f in "${fams[@]}"; do
    p=$C/rob_${f}_claude
    out=$(python3 "$R/tools/creature_workspace.py" claim --project "$p" --identity "engine:rob_$f" \
        --owner rob_t2r_B3 --budget 30 2>&1)
    rc=$?
    echo "== $f rc=$rc"
    echo "$out" | tail -5
    if [[ $rc -eq 0 ]]; then
        mkdir -p "$p/work"
        echo "$out" > "$p/work/lease_t2r.txt"
    fi
done
