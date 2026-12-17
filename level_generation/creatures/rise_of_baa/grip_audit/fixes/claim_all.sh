#!/usr/bin/env bash
# Grip fixes 2026-12-11: take a workspace lease on every project the coordinator's fix list touches.
# Tokens go to grip_audit/fixes/leases.txt (release with creature_workspace.py release ... --token <token>).
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
out=$repo/level_generation/creatures/rise_of_baa/grip_audit/fixes/leases.txt
: > "$out"
for d in rob_gorgon rob_soldier rob_zombie rob_wraith rob_troll rob_fallen_angel rob_corrupted_angel rob_crusader; do
    res=$(python3 "$repo/tools/creature_workspace.py" claim --project "$repo/level_generation/creatures/${d}_claude" \
        --identity "engine:$d" --owner rob_grip_fixes 2>&1)
    echo "$d :: $res" | tee -a "$out"
done
