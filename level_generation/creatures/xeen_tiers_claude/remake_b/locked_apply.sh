#!/usr/bin/env bash
# One binding step under the shared lock (REMAKE_BRIEF.md): bind entries into actors.yml, optional exact edits of
# source/monsters.yml (then build_world.py), and the actor-model validation (0 refused required).
#   locked_apply.sh <entries.yml|-> <monsters_edits.yml|-> "<actors.yml header note>"
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
here=$repo/level_generation/creatures/xeen_tiers_claude/remake_b
cd "$repo"
exec 9>output/xeen_locks/bindings.lock
flock 9
if [ "$1" != "-" ]; then
    python3 "$here/bind_entries.py" "$1" --note "$3"
fi
if [ "$2" != "-" ]; then
    python3 "$here/edit_text.py" assets_dev/worlds/xeen/source/monsters.yml "$2"
    python3 tools/xeen/build_world.py 2>&1 | tail -3
fi
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | tail -4
