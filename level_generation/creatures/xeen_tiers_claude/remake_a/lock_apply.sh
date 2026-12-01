#!/usr/bin/env bash
# remake_a: apply a binding file (and optionally a monsters.yml edit file) inside the bindings lock, then rebuild the
# world tables (when rows changed) and validate the actor models. Usage: lock_apply.sh <bind.yml> [<rows.json>] [--note "..."]
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here=$repo/level_generation/creatures/xeen_tiers_claude/remake_a
bind=$1; shift
rows=""
if [[ $# -gt 0 && $1 != --note ]]; then rows=$1; shift; fi
cd $repo
exec 9>output/xeen_locks/bindings.lock
flock 9
if [[ -n $rows ]]; then
    python3 $here/rows/edit_rows.py $rows
    python3 tools/xeen/build_world.py | tail -3
fi
python3 $here/bind_blocks.py $bind "$@"
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | grep -E -i "refused|descriptors|error" | tail -8
