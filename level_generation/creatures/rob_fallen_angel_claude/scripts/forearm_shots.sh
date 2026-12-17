#!/usr/bin/env bash
# Forearm fix: forearm_shots.py on one GLB in a heavy slot. Usage: forearm_shots.sh <glb> <out prefix> <pose>...
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
tok=$(cut -d' ' -f3 /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/work/lease_fix.txt)
out=$("$repo/level_generation/creatures/rise_of_baa/scripts/heavyslot.sh" 8 "$repo/tools/run_creature_blender.sh" \
  --token "$tok" level_generation/creatures/rob_fallen_angel_claude/scripts/forearm_shots.py "$@")
log=${out##*Blender log: }
grep -E "RENDERED|FAILED|Error|Traceback|line [0-9]+|AssertionError" "$log" | head -60
