#!/usr/bin/env bash
set -e
cd /home/pjasicek/github/OpenYAMM
python3 level_generation/creatures/xeen_demonhead_claude/scripts/bind_demonhead.py
python3 tools/xeen/build_world.py 2>&1 | tail -3
build-xeen/game/openyamm --world xeen --headless-validate-actor-models 2>&1 | tail -4
