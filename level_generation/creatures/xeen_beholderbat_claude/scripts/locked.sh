#!/usr/bin/env bash
# Run inside: flock output/xeen_locks/bindings.lock level_generation/creatures/xeen_beholderbat_claude/scripts/locked.sh
set -e
cd /home/pjasicek/github/OpenYAMM
python3 level_generation/creatures/xeen_beholderbat_claude/scripts/bind_beholderbat.py
python3 tools/xeen/build_world.py 2>&1 | tail -3
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | tail -4
