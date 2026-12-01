#!/usr/bin/env bash
# remake_c's binding step under the shared lock (REMAKE_BRIEF.md): entries built from the recipe against the
# re-read actors.yml, targeted block replacement, exact monsters.yml edits + build_world.py, actor-model validation.
#   lock_apply.sh <recipe.yml|-> <monsters_edits.yml|-> "<actors.yml header note>"
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
b=$repo/level_generation/creatures/xeen_tiers_claude/remake_b
here=$repo/level_generation/creatures/xeen_tiers_claude/remake_c
cd "$repo"
exec 9>output/xeen_locks/bindings.lock
flock 9
if [ "$1" != "-" ]; then
    mkdir -p output/xr-rebind-c
    python3 "$b/make_entries.py" "$1" output/xr-rebind-c/entries.yml
    python3 "$b/bind_entries.py" output/xr-rebind-c/entries.yml --note "$3"
fi
if [ "$2" != "-" ]; then
    python3 "$b/edit_text.py" assets_dev/worlds/xeen/source/monsters.yml "$2"
    python3 tools/xeen/build_world.py 2>&1 | tail -3
fi
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | tail -4
