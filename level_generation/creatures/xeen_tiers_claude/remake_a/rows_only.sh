#!/usr/bin/env bash
# remake_a: a monsters.yml edit alone inside the bindings lock, then build_world and the actor-model check.
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
exec 9>output/xeen_locks/bindings.lock
flock 9
python3 level_generation/creatures/xeen_tiers_claude/remake_a/rows/edit_rows.py $1
python3 tools/xeen/build_world.py | tail -2
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | grep -E -i "refused|descriptors|error" | tail -5
