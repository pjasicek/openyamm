#!/usr/bin/env bash
# Lane B2: the serpentfly's lease was claimed with --budget 30 (claim_all.sh); the orchestrator allows it 40 (its
# separate tier C wing paint). Release the lease and claim it again with --budget 40 (the only way creature_workspace.py
# sets credit_limit); the new token goes to work/lease_t2r.txt. Run only while no job of the project runs.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
p=$repo/level_generation/creatures/rob_serpentfly_claude
python3 "$repo/tools/creature_workspace.py" release --project "$p" --token "$(cat "$p/work/lease_t2r.txt")"
out=$(python3 "$repo/tools/creature_workspace.py" claim --project "$p" --identity engine:rob_serpentfly \
      --owner rob_t2r_B2 --budget 40)
echo "$out"
printf '%s\n' "$out" | grep -oE '"token": "[0-9a-f]{32}"' | grep -oE '[0-9a-f]{32}' > "$p/work/lease_t2r.txt"
echo "token $(cat "$p/work/lease_t2r.txt")"
