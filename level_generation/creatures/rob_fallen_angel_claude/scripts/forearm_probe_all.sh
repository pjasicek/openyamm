#!/usr/bin/env bash
# Forearm sweep: forearm_probe.py on installed rob_* models. Usage: forearm_probe_all.sh <stem>...
G=/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/gltf_venv/bin/python
for m in "$@"; do
  echo "=== $m"
  "$G" /home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fallen_angel_claude/scripts/forearm_probe.py \
    "/home/pjasicek/github/OpenYAMM/assets_source/engine/models/$m.glb" 2>&1 | grep -v "Warn\|frozen"
done
